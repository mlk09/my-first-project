"""Aurora theme: dark night sky with flowing aurora curtains, drifting bokeh and twinkling stars.

background(t) -> RGBA 1080x1920 PIL image. Rendered at quarter resolution and upscaled for speed.
Also provides cinematic post effects that work on float32 HxWx3 frames:
bloom(arr), whip(arr, k), streak(arr, t, t0, cx, cy), shockwave(img, t, t0, cx, cy).
"""
import math
from functools import lru_cache

import cv2
import numpy as np
from PIL import Image, ImageDraw

W, H = 1080, 1920
w, h = W // 4, H // 4
_yy, _xx = np.mgrid[0:h, 0:w].astype(np.float32)

TOP, BOT = np.array([6, 8, 26], np.float32), np.array([18, 6, 34], np.float32)
_BASE = (TOP + (BOT - TOP) * (_yy / h)[..., None]).astype(np.float32)

# (centre y, amplitude, waves across, speed, colour, thickness, strength)
BANDS = [
    (0.22, 0.05, 1.1, 0.55, (40, 255, 190), 10, 0.85),
    (0.34, 0.06, 0.8, -0.4, (120, 90, 255), 14, 0.75),
    (0.62, 0.05, 1.4, 0.35, (30, 200, 255), 11, 0.55),
    (0.80, 0.04, 0.9, -0.5, (255, 80, 200), 12, 0.40),
]


def _aurora(t):
    img = _BASE.copy()
    for i, (c, amp, fq, sp, col, th, k) in enumerate(BANDS):
        cy = (c * h + amp * h * np.sin(_xx / w * fq * 2 * math.pi + t * sp + i * 1.7)
              + 0.025 * h * np.sin(_xx / w * 2.6 * 2 * math.pi - t * sp * 0.8 + i))
        d = _yy - cy
        a = np.where(d < 0, np.exp(-(d / (th * 3.2)) ** 2), np.exp(-(d / th) ** 2))
        rays = 0.55 + 0.45 * np.sin(_xx / w * 2 * math.pi * 5 + t * 1.1 + i * 2.1) * np.sin(
            _xx / w * 2 * math.pi * 1.7 - t * 0.6)
        breathe = 0.8 + 0.2 * math.sin(t * 0.9 + i)
        img += (a * rays * k * breathe)[..., None] * np.array(col, np.float32) * 0.6
    return img


@lru_cache(None)
def _bokeh_sprite(r, col):
    s = r * 2 + 4
    yy, xx = np.mgrid[0:s, 0:s].astype(np.float32)
    d = np.hypot(xx - s / 2, yy - s / 2) / r
    a = np.clip(1.15 - d, 0, 1) ** 0.6 * 0.55 + np.exp(-((d - 0.92) / 0.08) ** 2) * 0.35
    a[d > 1.05] = 0
    return a[..., None] * np.array(col, np.float32)


_rng = np.random.default_rng(91)
BOKEH = [(_rng.uniform(0, W), _rng.uniform(0, H), int(_rng.uniform(18, 70)), _rng.uniform(8, 28),
          _rng.uniform(0, 6.28), [(60, 230, 200), (140, 110, 255), (80, 190, 255), (255, 120, 210)][k % 4])
         for k in range(22)]
STARS = [(int(_rng.uniform(0, W)), int(_rng.uniform(0, H * 0.75)), _rng.uniform(1.5, 4), _rng.uniform(0, 6.28))
         for _ in range(90)]


def background(t):
    img = cv2.resize(_aurora(t), (W, H), interpolation=cv2.INTER_CUBIC)
    for x0, y0, r, sp, ph, col in BOKEH:
        x = int((x0 + 18 * math.sin(t * 0.4 + ph)) % W)
        y = int((y0 - t * sp) % (H + 200)) - 100
        spr = _bokeh_sprite(r, col) * (0.35 + 0.25 * math.sin(t * 1.3 + ph))
        s = spr.shape[0]
        xa, ya = x - s // 2, y - s // 2
        xb, yb = max(xa, 0), max(ya, 0)
        xe, ye = min(xa + s, W), min(ya + s, H)
        if xe > xb and ye > yb:
            img[yb:ye, xb:xe] += spr[yb - ya:ye - ya, xb - xa:xe - xa]
    for x, y, r, ph in STARS:
        tw = 0.4 + 0.6 * max(0.0, math.sin(t * 2.2 + ph))
        cv2.circle(img, (x, y), int(r), (230 * tw, 235 * tw, 255 * tw), -1, cv2.LINE_AA)
    out = np.empty((H, W, 4), np.uint8)
    out[..., :3] = np.clip(img, 0, 255).astype(np.uint8)
    out[..., 3] = 255
    return Image.fromarray(out, "RGBA")


@lru_cache(None)
def vignette():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.hypot((xx - W / 2) / (W * 0.75), (yy - H / 2) / (H * 0.7))
    return np.clip(1.15 - 0.55 * d ** 2, 0.45, 1.0)[..., None].astype(np.float32)


# ------------------------------------------------------------------ cinematic post effects
def bloom(arr, thr=175, k=0.55):
    small = cv2.resize(arr, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    br = np.clip(small - thr, 0, None) * 1.6
    br = cv2.GaussianBlur(br, (0, 0), 9)
    return arr + cv2.resize(br, (W, H), interpolation=cv2.INTER_LINEAR) * k


def whip(arr, a, dur=0.28, direction=1):
    """horizontal whip-pan motion blur + slide right after a cut (a = time since cut)"""
    if not 0 <= a < dur:
        return arr
    q = 1 - a / dur
    k = int(140 * q * q) | 1
    if k > 1:
        arr = cv2.blur(arr, (k, 1))
    return np.roll(arr, int(direction * 90 * q * q * q), axis=1)


def streak(arr, t, t0, cx, cy, dur=0.7, col=(120, 200, 255)):
    """anamorphic lens streak: a thin horizontal flare through (cx, cy)"""
    a = t - t0
    if not 0 <= a < dur:
        return arr
    k = math.sin(math.pi * min(1.0, a / dur)) if a > 0.08 else a / 0.08
    xs = np.arange(W, dtype=np.float32)
    ys = np.arange(H, dtype=np.float32)
    hx = np.exp(-((xs - cx) / 520.0) ** 2)
    vy = np.exp(-((ys - cy) / 7.0) ** 2) + 0.35 * np.exp(-((ys - cy) / 30.0) ** 2)
    band = vy[:, None] * hx[None, :]
    core = np.exp(-(((xs[None, :] - cx) / 60.0) ** 2 + ((ys[:, None] - cy) / 60.0) ** 2))
    m = (band * 0.9 + core * 0.8) * k
    return arr + m[..., None] * np.array(col, np.float32)


def shockwave(img, t, t0, cx, cy, col=(120, 255, 190), dur=0.6, rmax=380):
    a = t - t0
    if not 0 <= a < dur:
        return
    q = a / dur
    r = rmax * (1 - (1 - q) ** 3)
    lay = Image.new("RGBA", img.size)
    d = ImageDraw.Draw(lay)
    al = int(230 * (1 - q))
    wdt = max(2, int(16 * (1 - q)))
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=col + (al,), width=wdt)
    r2 = r * 0.7
    d.ellipse((cx - r2, cy - r2, cx + r2, cy + r2), outline=(255, 255, 255, al // 2), width=max(1, wdt // 2))
    img.alpha_composite(lay)


def shine(layer, t, t0, dur=0.6, width=90):
    """diagonal light sweep over the opaque pixels of an RGBA layer"""
    a = t - t0
    if not 0 <= a < dur:
        return layer
    yy, xx = np.mgrid[0:layer.height, 0:layer.width].astype(np.float32)
    pos = -400 + (layer.width + 800) * (a / dur)
    band = np.exp(-(((xx + yy * 0.45) - pos - 300) / width) ** 2)
    al = np.asarray(layer.getchannel("A")).astype(np.float32) / 255
    m = (band * al * 230).astype(np.uint8)
    s = Image.new("RGBA", layer.size, (255, 255, 255, 0))
    s.putalpha(Image.fromarray(m))
    out = layer.copy()
    out.alpha_composite(s)
    return out
