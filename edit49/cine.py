"""Cinematic animated background for Bijli Ka Gyaan #4/#5 (copied from edit45) (replaces the cream comic sunburst in the video).
Deep gradient + coloured nebula + horizon glow (cached per palette), and per frame: drifting plexus network
(points + lines), rising bokeh, a perspective neon road grid scrolling towards the camera, light sweep and vignette.
Each scene has its own palette and palettes cross-fade on scene changes."""
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H = 1080, 1920
HW, HH = W // 2, H // 2
HORIZON = 1240                                   # full-res y of the road horizon

PALETTES = {
    "hook": (40, 150, 255),     # electric blue
    "geyser": (255, 90, 40),    # fiery orange-red
    "ac": (60, 200, 255),       # icy cyan
    "press": (255, 160, 40),    # amber
    "fan": (40, 230, 190),      # teal
    "led": (255, 205, 70),      # warm gold
    "cta": (180, 80, 255),      # purple
    "charger": (60, 220, 130),
    "phone": (60, 220, 130),
    "laptop": (90, 110, 255),
    "fridge": (110, 120, 255),
    "tv": (90, 110, 255),
    "router": (0, 200, 235),
    "settop": (255, 150, 40),
    "inverter": (255, 60, 60),
}
_BASE = {}
_rng = np.random.default_rng(7)
PTS = _rng.random((70, 2)) * [HW, HH * 0.72]
VEL = (_rng.random((70, 2)) - 0.5) * 0.9
BOKEH = _rng.random((26, 4))                     # x, phase, size, speed


def _vignette():
    yy, xx = np.mgrid[0:H, 0:W]
    r = np.sqrt(((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H * 0.45) / (H * 0.62)) ** 2)
    return np.clip(1.15 - 0.75 * r ** 2, 0.25, 1.0)[..., None].astype(np.float32)


VIG = _vignette()


def base(name):
    if name in _BASE:
        return _BASE[name]
    col = np.array(PALETTES[name], np.float32)
    g = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    img = (1 - g) * np.array([6, 9, 22], np.float32) + g * np.array([2, 3, 10], np.float32)
    img = np.broadcast_to(img, (H, W, 3)).copy()
    rng = np.random.default_rng(abs(hash(name)) % 1000)
    neb = rng.random((24, 14)).astype(np.float32)
    neb = np.array(Image.fromarray((neb * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)
                   .filter(ImageFilter.GaussianBlur(60)), np.float32)[..., None] / 255
    img += neb ** 2 * col * 0.45
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    glow = np.exp(-(((xx - W / 2) / 620) ** 2 + ((yy - 760) / 720) ** 2))[..., None]
    img += glow * col * 0.42
    hz = np.exp(-((yy - HORIZON) / 70) ** 2)[..., None] * np.exp(-((xx - W / 2) / 700) ** 2)[..., None]
    img += hz * (col * 0.8 + 60)
    _BASE[name] = img
    return img


def _anim(f, col):
    lay = Image.new("RGB", (HW, HH))
    d = ImageDraw.Draw(lay)
    c = tuple(int(v) for v in col)
    soft = tuple(int(v * 0.45) for v in col)
    # plexus network in the upper sky
    p = PTS + VEL * f
    p[:, 0] = np.abs((p[:, 0] % (2 * HW)) - HW)
    p[:, 1] = np.abs((p[:, 1] % (2 * HH * 0.72)) - HH * 0.72)
    for i in range(len(p)):
        dd = np.hypot(*(p[i + 1:] - p[i]).T)
        for j in np.nonzero(dd < 85)[0]:
            a = 1 - dd[j] / 85
            q = p[i + 1 + j]
            d.line((p[i][0], p[i][1], q[0], q[1]), fill=tuple(int(v * a * 0.6) for v in col), width=1)
    for x, y in p:
        d.ellipse((x - 1.6, y - 1.6, x + 1.6, y + 1.6), fill=c)
    # perspective road grid
    hz = HORIZON / 2
    vx = HW / 2
    for k in range(-9, 10):
        d.line((vx, hz, vx + k * 120, HH), fill=soft, width=1)
    sp = (f * 0.035) % 1
    for k in range(12):
        u = (k + sp) / 12
        y = hz + (HH - hz) * u ** 2.2
        a = min(1, u * 2.5)
        d.line((0, y, HW, y), fill=tuple(int(v * 0.6 * a) for v in col), width=1 if u < 0.5 else 2)
    # centre road lanes (yellow-ish dashes)
    for k in range(10):
        u = ((k + f * 0.06) % 10) / 10
        y0 = hz + (HH - hz) * u ** 2.2
        y1 = hz + (HH - hz) * min(1, u + 0.04) ** 2.2
        w0 = 1 + 5 * u
        d.polygon([(vx - w0, y0), (vx + w0, y0), (vx + w0 * 1.4, y1), (vx - w0 * 1.4, y1)], fill=(255, 220, 90))
    sharp = np.array(lay, np.float32)
    # bokeh rising
    bok = Image.new("RGB", (HW, HH))
    bd = ImageDraw.Draw(bok)
    for bx, ph, sz, spd in BOKEH:
        y = HH - ((ph * HH + f * (0.6 + spd * 1.4)) % (HH * 1.1))
        x = bx * HW + 12 * math.sin(f * 0.03 + ph * 9)
        r = 4 + sz * 14
        a = 0.35 + 0.35 * math.sin(f * 0.07 + ph * 6) ** 2
        bd.ellipse((x - r, y - r, x + r, y + r), fill=tuple(int(v * a) for v in col))
    bok = np.array(bok.filter(ImageFilter.GaussianBlur(3)), np.float32)
    glow = np.array(lay.filter(ImageFilter.GaussianBlur(4)), np.float32)
    return sharp * 0.8 + glow * 1.6 + bok


def frame_bg(f, name, prev=None, mix=1.0):
    col = np.array(PALETTES[name], np.float32)
    img = base(name)
    if prev is not None and mix < 1:
        pc = np.array(PALETTES[prev], np.float32)
        col = pc + (col - pc) * mix
        img = base(prev) * (1 - mix) + img * mix
    an = cv_resize(_anim(f, col))
    out = img + an
    sweep = (f * 9) % (W + 1400) - 700                     # slow diagonal light sweep
    xx = np.arange(W, dtype=np.float32)[None, :]
    yy = np.arange(H, dtype=np.float32)[:, None]
    out += (np.exp(-((xx + yy * 0.35 - sweep - 400) / 160) ** 2) * 18)[..., None]
    out *= VIG
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).convert("RGBA")


def cv_resize(a):
    import cv2
    return cv2.resize(a, (W, H), interpolation=cv2.INTER_LINEAR)
