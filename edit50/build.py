#!/usr/bin/env python3
"""'COMING SOON: AI Guard Robot' - making-of teaser for the 'IoT in 20 Seconds' playlist (20 s, 1080x1920, 24 fps).
Uses the user's 5 build photos (Ken Burns inside a neon HUD card over a blurred copy) and the best steady parts of
their making-of clip as B-roll (graded, full screen): HuskyLens + LED ring, the wheeled chassis, the box with the
controller's red LED, servos + wiring. Security-camera HUD (REC dot, scan line, corner brackets, target lock on the
HuskyLens), glitch/RGB-split transitions with white flashes, feature chips (AI vision, OLED eyes, servo neck, wheels,
speaker + LED alarm), a BUILD PROGRESS bar, a big glitching COMING SOON end card and the Like / Share / Subscribe page.
Dark synth music (sub-bass pulse, arp, drums, riser, impact) + siren, whooshes, glitch and HUD beeps.
Usage: python3 edit50/build.py [preview FRAMES OUT]"""
import importlib.util
import math
import os
import subprocess
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")


def _load(name, path):
    sp = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m)
    return m


e43 = _load("e43", os.path.join(ROOT, "edit43", "build.py"))
b31, b = e43.b31, e43.b
fx, e5, font, pop_s, ease = b.fx, b.e5, b.font, b.pop_s, b.ease
MONT, BOLD = b.MONT, b.BOLD
W, H, FPS, SR = 1080, 1920, 24, 48000
INK, WHT, YEL = (15, 18, 26), (255, 255, 255), (255, 214, 10)
RED, CYAN, GRN, ORG, PURP = (255, 50, 60), (0, 225, 255), (60, 235, 120), (255, 150, 40), (150, 80, 255)
ASSETS = os.path.join(HERE, "assets")
WORK = os.path.join(HERE, "work")
OUT = os.path.join(HERE, "output", "ai-guard-robot-coming-soon-SHORT.mp4")

# B-roll segments from the user's clip: name -> (start s, duration s)
BROLL = {"husky": (0.2, 2.1), "wheels": (5.6, 1.9), "top": (12.0, 2.0), "redled": (15.9, 2.1), "servo": (23.8, 1.7)}
PHOTOS = {"full": "p5_full_body.jpg", "head": "p2_head_huskylens.jpg", "back": "p1_back_wiring.jpg",
          "speaker": "p3_body_speaker.jpg", "inside": "p4_inside_servos.jpg"}

# timeline: (start frame, kind, source, feature index or None)
SHOTS = [
    (0, "broll", "redled", None),
    (42, "photo", "full", None),
    (90, "broll", "husky", 0),
    (138, "photo", "head", 1),
    (186, "photo", "back", 2),
    (228, "broll", "wheels", 3),
    (270, "photo", "speaker", 4),
    (312, "broll", "top", "build"),
    (330, "photo", "inside", "build"),
    (348, "broll", "servo", "build"),
    (366, "end", "full", None),
]
CLIP, OUTRO = 408, 72
TOTAL = CLIP + OUTRO
FEATURES = [  # emoji, title, subtitle, colour
    ("👁", "AI Vision", "HuskyLens se chehra pehchaanega", CYAN),
    ("👀", "OLED Eyes", "Aankhon se expressions dikhayega", YEL),
    ("🔄", "Servo Neck", "Sar ghuma ke chaaron taraf nazar", GRN),
    ("🛞", "Wheels", "Ghar me PATROL karega", ORG),
    ("🔊", "Voice + LED Alarm", "Chor dikha to turant ALERT!", RED),
]


def t(f):
    return f / FPS


def F(s, path=MONT):
    return font(path, max(1, int(s)))


def stext(d, xy, s, size, fill, stroke=None, anchor="mm", path=MONT):
    if size < 6:
        return
    d.text(xy, s, font=F(size, path), fill=fill, anchor=anchor,
           stroke_width=stroke if stroke is not None else max(3, int(size / 10)), stroke_fill=(0, 0, 0))


def fit(d, s, size, maxw, path=MONT):
    return min(size, size * maxw / max(1, d.textlength(s, font=F(size, path))))


# ------------------------------------------------------------------ sources
def extract_broll():
    os.makedirs(os.path.join(WORK, "broll"), exist_ok=True)
    for name, (ss, dur) in BROLL.items():
        first = os.path.join(WORK, "broll", f"{name}_001.jpg")
        if os.path.exists(first):
            continue
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(ss), "-t", str(dur), "-i", os.path.join(ASSETS, "broll.mp4"),
                        "-vf", f"fps={FPS},scale=1080:-2,crop=1080:1920", "-q:v", "2",
                        os.path.join(WORK, "broll", f"{name}_%03d.jpg")], check=True)


_CACHE = {}


def photo(name):
    if name not in _CACHE:
        _CACHE[name] = Image.open(os.path.join(ASSETS, PHOTOS[name])).convert("RGB")
    return _CACHE[name]


def cover(im, w, h, z=1.0, px=0.5, py=0.5):
    s = max(w / im.width, h / im.height) * z
    nw, nh = int(im.width * s), int(im.height * s)
    r = im.resize((nw, nh), Image.BILINEAR)
    x, y = int((nw - w) * px), int((nh - h) * py)
    return r.crop((x, y, x + w, y + h))


def grade(arr, warm=0.0):
    a = arr.astype(np.float32) / 255
    a = np.clip((a - 0.5) * 1.18 + 0.5, 0, 1)                       # contrast
    lum = a.mean(axis=2, keepdims=True)
    teal = np.array([0.0, 0.06, 0.10], np.float32)
    a = a + (1 - lum) * teal * 0.6 - 0.02                            # teal shadows
    a[..., 0] += warm * lum[..., 0] * 0.08
    return np.clip(a * 255, 0, 255).astype(np.uint8)


_VIG = None


def vignette(arr):
    global _VIG
    if _VIG is None:
        yy, xx = np.mgrid[0:H, 0:W]
        r = np.sqrt(((xx - W / 2) / (W * 0.7)) ** 2 + ((yy - H / 2) / (H * 0.62)) ** 2)
        _VIG = np.clip(1.1 - 0.6 * r ** 2, 0.3, 1)[..., None].astype(np.float32)
    return (arr.astype(np.float32) * _VIG).astype(np.uint8)


def broll_frame(name, a):
    n = len([p for p in os.listdir(os.path.join(WORK, "broll")) if p.startswith(name + "_")])
    k = min(n, max(1, a + 1))
    im = np.array(Image.open(os.path.join(WORK, "broll", f"{name}_{k:03d}.jpg")).convert("RGB"))
    im = b.zoom(im, 1.04 + 0.03 * a / 48)                             # slow push-in
    return vignette(grade(im))


def photo_frame(name, a, dur):
    im = photo(name)
    u = a / max(1, dur)
    bg = cover(im, W // 4, H // 4).filter(ImageFilter.GaussianBlur(10)).resize((W, H))
    bg = Image.fromarray((np.array(bg).astype(np.float32) * 0.35).astype(np.uint8)).convert("RGBA")
    cw, ch = 940, 1180
    card = cover(im, cw, ch, z=1.0 + 0.10 * u, px=0.5, py=0.3 + 0.2 * u)
    lay = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(lay)
    x0, y0 = (W - cw) // 2, 330
    d.rounded_rectangle((x0 - 14, y0 - 14, x0 + cw + 14, y0 + ch + 14), 30, fill=(0, 0, 0, 160))
    bg.alpha_composite(lay)
    bg.paste(Image.fromarray(grade(np.array(card), warm=0.4)), (x0, y0))
    d = ImageDraw.Draw(bg)
    d.rectangle((x0, y0, x0 + cw, y0 + ch), outline=CYAN + (255,), width=4)
    b.corner_frame(d, (x0 - 24, y0 - 24, x0 + cw + 24, y0 + ch + 24), min(1, a / 6), col=CYAN + (255,), w=8, L=90)
    return np.array(bg.convert("RGB"))


# ------------------------------------------------------------------ overlays
def hud(lay, f, a, target=False):
    d = ImageDraw.Draw(lay)
    if (f // 12) % 2 == 0:                                            # REC dot
        d.ellipse((60, 214, 92, 246), fill=RED + (255,))
    stext(d, (108, 230), "REC", 34, WHT, stroke=3, anchor="lm")
    stext(d, (W - 60, 230), f"CAM-01  {f // 24:02d}:{(f % 24) * 4:02d}", 30, (200, 230, 240), stroke=3, anchor="rm", path=BOLD)
    y = 260 + (f * 22) % (H - 420)                                    # scan line
    g = Image.new("RGBA", (W, 60))
    ImageDraw.Draw(g).rectangle((0, 26, W, 34), fill=CYAN + (120,))
    lay.alpha_composite(g.filter(ImageFilter.GaussianBlur(6)), (0, int(y)))
    d = ImageDraw.Draw(lay)
    for yy in range(0, H, 6):                                         # faint scanlines
        d.line((0, yy, W, yy), fill=(0, 0, 0, 28))
    if target:                                                         # lock-on box around the HuskyLens
        u = ease(min(1, a / 14))
        cx, cy, s = 470, 470, 330 - 130 * u
        col = (GRN if a > 16 else YEL) + (255,)
        b.corner_frame(d, (cx - s, cy - s, cx + s, cy + s), 1, col=col, w=7, L=70)
        d.line((cx - 30, cy, cx + 30, cy), fill=col, width=3)
        d.line((cx, cy - 30, cx, cy + 30), fill=col, width=3)
        if a > 16:
            d.rounded_rectangle((cx - s, cy + s + 14, cx - s + 330, cy + s + 70), 10, fill=(0, 0, 0, 190))
            stext(d, (cx - s + 165, cy + s + 42), "AI VISION: ON", 32, GRN, stroke=0)


def header(lay, f):
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle((40, 34, 420, 98), 30, fill=(0, 0, 0, 180), outline=CYAN + (255,), width=3)
    stext(d, (230, 66), "IoT in 20 Seconds", 30, CYAN, stroke=0)
    e43.badge(lay, d)
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle((40, 120, 330, 180), 26, fill=RED + (255,))
    stext(d, (185, 150), "MAKING OF", 34, WHT, stroke=0)
    stext(d, (350, 152), "AI GUARD ROBOT", 54, WHT, anchor="lm")
    lay.alpha_composite(e5.emoji("🤖", 58), (350 + int(d.textlength("AI GUARD ROBOT", font=F(54))) + 14, 120))


def feature_chip(lay, k, a):
    em, title, sub, col = FEATURES[k]
    u = ease(min(1, a / 7))
    x = -1000 * (1 - u)
    d = ImageDraw.Draw(lay)
    box = (40 + x, 1490, 1040 + x, 1690)
    d.rounded_rectangle(box, 36, fill=(5, 10, 20, 225), outline=col + (255,), width=5)
    d.rounded_rectangle((70 + x, 1462, 330 + x, 1512), 22, fill=col + (255,))
    stext(d, (200 + x, 1487), f"FEATURE {k + 1}/5", 28, INK, stroke=0)
    lay.alpha_composite(e5.emoji(em, 120), (int(80 + x), 1530))
    d = ImageDraw.Draw(lay)
    stext(d, (230 + x, 1560), title, fit(d, title, 60, 780), col, anchor="lm")
    stext(d, (230 + x, 1632), sub, fit(d, sub, 40, 780, BOLD), WHT, stroke=2, anchor="lm", path=BOLD)


def build_chip(lay, f):
    a = f - 312
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle((40, 1490, 1040, 1690), 36, fill=(5, 10, 20, 225), outline=YEL + (255,), width=5)
    stext(d, (90, 1550), "BUILD PROGRESS", 46, YEL, anchor="lm")
    p = 0.7 * ease(min(1, a / 40))
    d.rounded_rectangle((90, 1600, 990, 1650), 25, fill=(40, 45, 60, 255))
    d.rounded_rectangle((90, 1600, 90 + 900 * max(p, 0.04), 1650), 25, fill=GRN + (255,))
    stext(d, (990, 1550), f"{int(p * 100)}%", 50, GRN, anchor="rm")
    lay.alpha_composite(e5.emoji("🛠", 70), (int(90 + d.textlength("BUILD PROGRESS", font=F(46)) + 20), 1512))


def glitch_title(lay, f, text, y, size, col, a):
    d = ImageDraw.Draw(lay)
    s = pop_s(a, 6)
    if s < 0.05:
        return
    jit = (np.random.default_rng(f).integers(-14, 15) if (f % 9 < 3) else 0)
    size = fit(d, text, size, 900) * s
    for dx, c in ((-6 + jit, (255, 0, 60, 170)), (6 - jit, (0, 230, 255, 170))):
        d.text((W / 2 + dx, y), text, font=F(size), fill=c, anchor="mm")
    stext(d, (W / 2, y), text, size, col)


def hook(lay, f):
    glitch_title(lay, f, "COMING SOON", 760, 150, RED, f - 4)
    d = ImageDraw.Draw(lay)
    if f > 12:
        s = pop_s(f - 12, 6)
        stext(d, (W / 2 - 40, 920), "AI GUARD ROBOT", 92 * s, WHT)
        if s > 0.9:
            lay.alpha_composite(e5.emoji("🤖", 100), (int(W / 2 - 40 + d.textlength("AI GUARD ROBOT", font=F(92)) / 2 + 14), 865))
    if f > 22:
        d = ImageDraw.Draw(lay)
        u = pop_s(f - 22, 6)
        d.rounded_rectangle((W / 2 - 360 * u, 1030, W / 2 + 360 * u, 1110), 40, fill=(0, 0, 0, 200), outline=CYAN + (255,), width=4)
        if u > 0.9:
            stext(d, (W / 2, 1070), "Ghar ka naya CHOWKIDAR!", 44, CYAN, stroke=0)
    if f > 30:
        d = ImageDraw.Draw(lay)
        d.rounded_rectangle((W / 2 - 210, 1150, W / 2 + 210, 1210), 30, fill=YEL + (255,))
        stext(d, (W / 2, 1180), "Making shuru 👇".replace(" 👇", ""), 36, INK, stroke=0)


def end_card(lay, f):
    a = f - 366
    glitch_title(lay, f, "COMING SOON", 700, 160, RED, a)
    d = ImageDraw.Draw(lay)
    if a > 6:
        s = pop_s(a - 6, 6)
        stext(d, (W / 2, 860), "AI GUARD ROBOT", fit(d, "AI GUARD ROBOT", 100, 940) * s, WHT)
        if s > 0.9:
            lay.alpha_composite(e5.emoji("🤖", 120), (W // 2 - 140, 940))
            lay.alpha_composite(e5.emoji("🛡", 120), (W // 2 + 20, 940))
    if a > 14:
        d = ImageDraw.Draw(lay)
        u = pop_s(a - 14, 6)
        d.rounded_rectangle((W / 2 - 400 * u, 1120, W / 2 + 400 * u, 1220), 50, fill=RED + (255,))
        if u > 0.9:
            stext(d, (W / 2, 1170), "Full video jaldi aa raha hai!", 44, WHT, stroke=0)
    if a > 22:
        d = ImageDraw.Draw(lay)
        stext(d, (W / 2 - 45, 1300), "Bell icon daba do", 50 * pop_s(a - 22, 5), YEL)
        if a > 27:
            ang = 20 * math.sin(a * 1.2)
            tw = d.textlength("Bell icon daba do", font=F(50))
            lay.alpha_composite(e5.emoji("🔔", 70).rotate(ang, resample=Image.BICUBIC), (int(W / 2 - 45 + tw / 2 + 14), 1262))


def glitch(fr, k, seed):
    """RGB split + sliced horizontal offsets for k frames after a cut (k=1 strongest)."""
    rng = np.random.default_rng(seed)
    amt = int(28 * k)
    out = fr.copy()
    out[..., 0] = np.roll(fr[..., 0], amt, axis=1)
    out[..., 2] = np.roll(fr[..., 2], -amt, axis=1)
    for _ in range(int(8 * k)):
        y0 = rng.integers(0, H - 60)
        h = rng.integers(10, 80)
        out[y0:y0 + h] = np.roll(out[y0:y0 + h], rng.integers(-120, 120), axis=1)
    return out


def shot_at(f):
    i = max(j for j in range(len(SHOTS)) if f >= SHOTS[j][0])
    s0 = SHOTS[i][0]
    s1 = SHOTS[i + 1][0] if i + 1 < len(SHOTS) else CLIP
    return i, f - s0, s1 - s0


def frame(f):
    i, a, dur = shot_at(f)
    _, kind, src, feat = SHOTS[i]
    if kind == "broll":
        base = broll_frame(src, a)
        if i == 0:
            base = (base.astype(np.float32) * 0.55).astype(np.uint8)
    elif kind == "photo":
        base = photo_frame(src, a, dur)
    else:                                                              # end card over the dimmed full-body photo
        base = photo_frame("full", a + 30, 60)
        base = (base.astype(np.float32) * 0.4).astype(np.uint8)
    im = Image.fromarray(base).convert("RGBA")
    top = Image.new("RGBA", (W, H))
    sh = Image.new("L", (1, H))
    sh.putdata([int(200 * max(0, 1 - y_ / 300)) for y_ in range(H)])
    top.putalpha(sh.resize((W, H)))
    im.alpha_composite(top)
    lay = Image.new("RGBA", (W, H))
    hud(lay, f, a, target=(src == "husky" and kind == "broll"))
    if i == 0:
        hook(lay, f)
    elif kind == "end":
        end_card(lay, f)
    else:
        header(lay, f)
        if feat == "build":
            build_chip(lay, f)
        elif feat is not None:
            feature_chip(lay, feat, a)
        else:
            d = ImageDraw.Draw(lay)
            u = ease(min(1, a / 7))
            d.rounded_rectangle((40 - 1000 * (1 - u), 1490, 1040 - 1000 * (1 - u), 1640), 36, fill=(5, 10, 20, 225), outline=GRN + (255,), width=5)
            stext(d, (540 - 1000 * (1 - u), 1540), "Step 1: Body taiyaar ✅".replace(" ✅", ""), 54, GRN)
            stext(d, (540 - 1000 * (1 - u), 1600), "Cardboard + black finish, ab andar ki wiring", 36, WHT, stroke=2, path=BOLD)
    im.alpha_composite(lay)
    out = np.array(im.convert("RGB"))
    if a < 5 and f > 0:                                               # glitch cut + flash + zoom punch
        k = 1 - a / 5
        out = glitch(out, k, f)
        out = b.zoom(out, 1 + 0.06 * k)
        if a < 2:
            out = np.clip(out.astype(np.float32) + 120 * (1 - a / 2), 0, 255).astype(np.uint8)
    b.rainbow_bar(out, int(W * (f + 1) / TOTAL))
    return out


# ------------------------------------------------------------------ audio
def music(total):
    """Dark 110 BPM synth: sub-bass 8ths, square arp in A minor, kick/clap from the first cut, riser into the end card."""
    bpm, n = 110, int(total * SR)
    beat = 60 / bpm
    out = np.zeros(n)
    prog = [(55.0, [220.0, 261.6, 329.6]), (43.65, [174.6, 220.0, 261.6]), (49.0, [196.0, 246.9, 293.7]),
            (41.2, [164.8, 196.0, 246.9])]
    k = 0
    while k * beat < total:
        t0 = k * beat
        bar, pos = divmod(k, 4)
        root, ch = prog[bar % 4]
        for s in range(2):
            fx.place(out, fx.synth_note(root, beat / 2 * 0.85, "saw", 2, 300) * 0.55, t0 + s * beat / 2, 1.0)
        for s in range(4):
            fx.place(out, b.sq(ch[(pos * 4 + s) % 3] * 2, beat / 4 * 0.7, 0.25, 0.06), t0 + s * beat / 4, 1.0)
        if t0 >= t(42) - 0.05:
            nz = int(0.08 * SR)
            if pos in (0, 2):
                kick = np.sin(2 * np.pi * np.cumsum(np.linspace(110, 40, nz)) / SR) * np.exp(-np.arange(nz) / SR * 30)
                fx.place(out, kick * 1.2, t0, 1.0)
            else:
                fx.place(out, fx.filt(fx.noise(nz, k), "bandpass", [1200, 5000]) * np.exp(-np.arange(nz) / SR * 30) * 0.7, t0, 1.0)
        k += 1
    r0, r1 = int(t(330) * SR), int(t(366) * SR)                         # riser into COMING SOON
    rn = fx.filt(fx.noise(r1 - r0, 77), "highpass", 2000) * np.linspace(0, 0.8, r1 - r0) ** 2
    out[r0:r1] += rn
    return out / np.max(np.abs(out)) * 0.9


def siren(dur=1.2):
    n = int(dur * SR)
    tt = np.arange(n) / SR
    fr_ = np.where((tt * 3).astype(int) % 2 == 0, 880, 660)
    return np.sign(np.sin(2 * np.pi * np.cumsum(fr_) / SR)) * 0.18 * np.minimum(1, (dur - tt) * 6)


def glitch_snd(seed):
    n = int(0.18 * SR)
    g = fx.noise(n, seed) * (np.random.default_rng(seed).random(n // 400 + 1).repeat(400)[:n] > 0.5)
    return fx.filt(g, "bandpass", [800, 6000]) * 0.6


def hud_beep():
    n = int(0.08 * SR)
    return np.sin(2 * np.pi * 1760 * np.arange(n) / SR) * np.exp(-np.arange(n) / SR * 25) * 0.4


def build_audio():
    os.makedirs(WORK, exist_ok=True)
    total = TOTAL / FPS
    fx.write_wav(os.path.join(WORK, "music.wav"), music(total + 0.05))
    buf = np.zeros(int((total + 0.05) * SR))
    P = fx.place
    P(buf, fx.boom()[: int(0.7 * SR)], 0.0, 0.5)
    P(buf, siren(), 0.15, 0.5)
    P(buf, fx.boom()[: int(0.4 * SR)], t(12), 0.4)
    for s0, kind, src, feat in SHOTS[1:]:
        P(buf, fx.whoosh(0.3, s0) * 0.6, max(0, t(s0) - 0.12), 0.4)
        P(buf, glitch_snd(s0), t(s0), 0.5)
        if isinstance(feat, int):
            P(buf, hud_beep(), t(s0 + 6), 0.5)
            P(buf, hud_beep(), t(s0 + 9), 0.4)
    for k in range(312, 352, 3):                                       # progress ticks
        P(buf, hud_beep()[: int(0.03 * SR)], t(k), 0.25)
    P(buf, b.ok_beep(), t(90 + 16), 0.4)                                # target lock
    P(buf, fx.boom()[: int(0.9 * SR)], t(366), 0.7)
    P(buf, fx.ding(), t(366 + 28), 0.4)
    P(buf, fx.whoosh(0.4, 5) * 0.6, t(CLIP) - 0.2, 0.45)
    for a_ in b31.BTN_POP:
        P(buf, fx.pop(), t(CLIP + a_), 0.35)
    for a_ in b31.BTN_PRESS:
        P(buf, b.ok_beep()[: int(0.09 * SR)] * 0.6, t(CLIP + a_), 0.4)
    P(buf, fx.ding(), t(CLIP + b31.BTN_PRESS[2] + 1), 0.5)
    fx.write_wav(os.path.join(WORK, "sfx.wav"), buf)
    fc = ("[0:a]loudnorm=I=-19:TP=-3,aformat=sample_rates=48000:channel_layouts=stereo[m];"
          "[1:a]aformat=sample_rates=48000:channel_layouts=stereo[s];"
          "[m][s]amix=inputs=2:normalize=0,"
          f"loudnorm=I=-14:TP=-1:LRA=9,aresample=48000,asetpts=N/SR/TB,apad=whole_dur={total:.3f}[out]")
    fx.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(WORK, "music.wav"), "-i", os.path.join(WORK, "sfx.wav"),
            "-filter_complex", fc, "-map", "[out]", "-t", f"{total:.3f}", os.path.join(WORK, "mix.wav")])


def build_video():
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                            "-r", str(FPS), "-i", "pipe:", "-i", os.path.join(WORK, "mix.wav"),
                            "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-pix_fmt", "yuv420p",
                            "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", "-shortest", OUT], stdin=subprocess.PIPE)
    last = None
    for f in range(TOTAL):
        if f < CLIP:
            fr = frame(f)
            last = fr
        else:
            fr = b31.outro(f - CLIP, last, "Launch miss mat karna!", badge=e43.badge, dim=0.5, sub_big=True)
            if f - CLIP < 4:
                k = 1 - (f - CLIP) / 4
                fr = b.zoom(cv2.GaussianBlur(fr, (0, 0), 1 + 18 * k), 1 + 0.05 * k)
        enc.stdin.write(np.ascontiguousarray(fr).tobytes())
    enc.stdin.close()
    enc.wait()
    print("wrote", OUT)


if __name__ == "__main__":
    extract_broll()
    if len(sys.argv) > 1 and sys.argv[1] == "preview":
        fs = [int(v) for v in sys.argv[2].split(",")]
        ims = [Image.fromarray(frame(f)).resize((300, 533)) for f in fs]
        c = Image.new("RGB", (300 * len(ims), 533))
        for k_, im_ in enumerate(ims):
            c.paste(im_, (k_ * 300, 0))
        c.save(sys.argv[3])
    else:
        build_audio()
        build_video()
