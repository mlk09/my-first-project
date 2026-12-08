#!/usr/bin/env python3
"""Python ki Pathshala - PYTHON INTERVIEW Q #2: even or odd, AURORA theme (about 19.3 s with the voice-over)

Very short "Write a Python program to ..." format: question card, an if/else program typed in the editor,
run with input 7 -> Odd, then what % means (7 % 2 = 1 -> ODD, 8 % 2 = 0 -> EVEN), short end screen.
Synced to the ElevenLabs voice-over in voice/even_odd.mp3 (21.7 s).

Usage:  python3 edit39/build_prog02.py
"""
import math
import os
import subprocess
import sys
from functools import lru_cache

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "edit11"))
sys.path.insert(0, os.path.join(HERE, "..", "brand"))
import build_ep04 as p4   # noqa: E402  EP 04 engine: typewriter, editor + terminal, captions, mascot
import plexus_bg as pb    # noqa: E402,F401
import cream_theme as ct  # noqa: E402
import aurora_theme as au  # noqa: E402
import aurora_audio as aa  # noqa: E402

fx, bs, mb, es = p4.fx, p4.bs, p4.mb, p4.es
clamp, ease, pop, paste = p4.clamp, p4.ease, p4.pop, p4.paste
W, H, FPS, SR = p4.W, p4.H, p4.FPS, p4.SR
CAP, MONO = p4.CAP, p4.MONO
WHITE, YEL, GREEN, RED, ORANGE, GREY = p4.WHITE, p4.YEL, p4.GREEN, p4.RED, p4.ORANGE, p4.GREY
CYAN, ICE = (80, 210, 255), (170, 225, 255)
es.NEXT = "Q #3: SWAP"

SCENES = [(0.0, "hook"), (3.4, "param"), (12.2, "trap")]
ERR_T = 9999.0
OK_T = 11.32
END0 = 19.6
END_DUR = 2.5
TOTAL = END0 + END_DUR
OUT = os.path.join(HERE, "output", "Python_Interview_Q02_Even_Odd.mp4")
WORK = os.path.join(HERE, "work")
NEVER = 9999.0
VOICE = os.path.join(HERE, "voice", "even_odd.mp3")   # ElevenLabs voice-over, lines synced below


def glow(im, col, r=10):
    """p4.glow pads by 3r; crop back so the result stays registered with the input"""
    g = p4.glow(im, col, r)
    p = r * 3
    return g.crop((p, p, p + im.width, p + im.height))


p4.CODE_FS = 44
p4.CODE_CPS = 30.0
p4.EDITOR = {
    "param": {
        "code": [[('n = int(input("n: "))', 3.5)], [("if n % 2 == 0:", 4.9)], [('    print("Even")', 7.3)],
                 [("else:", 8.1)], [('    print("Odd")', 8.3)]],
        "run": 9.37,
        "term": [("$ python main.py", GREY, 9.5, None), ("n: ", WHITE, 9.7, ("7", 10.3)), ("Odd", GREEN, OK_T, None)],
        "wait": (NEVER, NEVER), "enter": 10.85, "ok": OK_T,
    },
}
p4.CAPTIONS = [
    (0.2, "*INTERVIEW* KA FAVOURITE SAWAAL!"), (1.6, "SIRF *if* *else* SE!"),
    (3.5, "*input()* SE NUMBER LO"), (4.9, "*%* SE 2 SE BHAAG KARO"), (6.1, "BAAKI *0* = EVEN"),
    (8.1, "WARNA *ODD*"), (9.37, "*RUN* KARO"), (10.1, "7 DAALO"), (OK_T, "+7 HAI ODD!+"),
    (12.3, "*%* = BAAKI (REMAINDER)"), (15.5, "BAAKI 1 = *ODD*"), (18.2, "+BAAKI 0 = EVEN+"),
]
p4.REACT = [(OK_T + 0.1, "Easy!", GREEN)]
p4.END0 = END0
p4.ERR_T = ERR_T


# ------------------------------------------------------------------ background + cinematic layers
@lru_cache(None)
def light_cone():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    cone = np.exp(-((xx - W / 2) / (150 + 0.5 * yy)) ** 2) * np.exp(-yy / 1100)
    core = np.exp(-(((xx - W / 2) / 240) ** 2 + ((yy + 40) / 240) ** 2))
    a = np.clip(cone * 0.5 + core * 0.9, 0, 1)
    out = np.zeros((H, W, 4), np.uint8)
    out[..., 0], out[..., 1], out[..., 2] = 110, 180, 255
    out[..., 3] = (a * 95).astype(np.uint8)
    return Image.fromarray(out)


@lru_cache(None)
def star4(s):
    im = Image.new("RGBA", (s * 2, s * 2))
    c = s
    ImageDraw.Draw(im).polygon([(c, 0), (c + s * .22, c - s * .22), (2 * s, c), (c + s * .22, c + s * .22), (c, 2 * s),
                                (c - s * .22, c + s * .22), (0, c), (c - s * .22, c - s * .22)], fill=(255, 160, 50, 255))
    return im


def speed_lines(t, strength):
    lay = Image.new("RGBA", (W // 2, H // 2))
    d = ImageDraw.Draw(lay)
    rng = np.random.default_rng(int(t * 12))
    cx, cy = W / 4, 330
    for _ in range(50):
        ang = rng.uniform(0, 2 * math.pi)
        r0 = rng.uniform(250, 370)
        r1 = r0 + rng.uniform(250, 700)
        pts = [(cx + r0 * math.cos(ang), cy + r0 * math.sin(ang)),
               (cx + r1 * math.cos(ang + .012), cy + r1 * math.sin(ang + .012)),
               (cx + r1 * math.cos(ang - .012), cy + r1 * math.sin(ang - .012))]
        d.polygon(pts, fill=(170, 220, 255, int(rng.uniform(25, 70) * strength)))
    return lay.resize((W, H), Image.BILINEAR)


def background(t):
    fr = au.background(t)
    if t < 3.4:
        fr.alpha_composite(speed_lines(t, 1.0 if t < 3.0 else 1 - (t - 3.0) / 0.4))
    rng = np.random.default_rng(23)
    for k in range(6):
        x0, y0, sp = rng.uniform(80, W - 80), rng.uniform(300, H - 200), rng.uniform(6, 14)
        tw = 0.5 + 0.5 * math.sin(t * rng.uniform(1.5, 3) + k)
        paste(fr, star4(int(12 + 8 * tw)), x0, (y0 - t * sp) % (H - 300) + 250, 1, 0.2 + 0.4 * tw)
    return fr


p4.background = background


def energy_glow(layer, t, col=CYAN):
    a = np.asarray(layer.getchannel("A"))
    flick = 0.85 + 0.15 * math.sin(t * 23) * math.sin(t * 7.3)
    out = Image.new("RGBA", layer.size)
    for r, c, k in ((40, (150, 170, 255), 0.7), (16, (255, 200, 120), 0.9)):
        g = Image.fromarray(a).filter(ImageFilter.GaussianBlur(r)).point(lambda v: min(255, int(v * k * flick)))
        cl = Image.new("RGBA", layer.size, c + (0,))
        cl.putalpha(g)
        out.alpha_composite(cl)
    d = ImageDraw.Draw(out)
    rng = np.random.default_rng(7)
    for _ in range(16):
        x = rng.uniform(220, 860)
        sp = rng.uniform(80, 170)
        y = 870 - ((t * sp + rng.uniform(0, 320)) % 320)
        s = rng.uniform(2.5, 6)
        d.ellipse((x - s, y - s, x + s, y + s), fill=(255, 150, 40, int(220 * (1 - (870 - y) / 320))))
    out.alpha_composite(layer)
    return out


# ------------------------------------------------------------------ scenes
def draw_hook(st, t):
    paste(st, p4.pill("PYTHON INTERVIEW Q #2", (60, 70, 210), 50), 540, 470, pop(t - 0.05, 0.3))
    p4.type_text(st, t, 0.1, "Write a Python program", CAP, 76, WHITE, 540, 640, cps=30)
    lay = Image.new("RGBA", (W, H))
    p4.type_text(lay, t, 1.5, "to check even or odd", CAP, 84, YEL, 540, 785, cps=18, cursor=False)
    st.alpha_composite(energy_glow(au.shine(lay, t, 2.5), t))
    rb = mb.ribbon([("EVEN YA ODD?", (20, 20, 20), False)], mb.font(mb.BALOO, 54, "ExtraBold"), 100, 34,
                   fill=YEL)
    paste(st, rb, 540, 990, pop(t - 2.5), 1, -2)
    if "m" not in p4._C:
        p4._C["m"] = mb.mascot(380)
    paste(st, p4._C["m"], 800, 1240, pop(t - 2.8, 0.4))
    if t > 3.0:
        paste(st, mb.bubble("Interview Q!", mb.font(mb.BALOO, 42, "ExtraBold"), 22), 450, 1150, pop(t - 3.0, 0.3))


TRAP = [(13.9, "7 % 2", "1", ORANGE, 14.8, 15.5, "ODD"), (16.75, "8 % 2", "0", GREEN, 17.6, 18.2, "EVEN")]


def draw_trap(st, t):
    p4.type_text(st, t, 12.25, "% KA MATLAB?", CAP, 100, ct.HOT, 540, 470, cps=24, cursor=False)
    for k, (t0, expr, res, col, tr, tv, tag) in enumerate(TRAP):
        if t < t0:
            continue
        y = 720 + 300 * k
        paste(st, chip_img(expr, col, 56), 330, y, pop(t - t0, 0.3))
        paste(st, mb.outlined("=", mb.font(mb.BALOO, 110, "ExtraBold"), WHITE, 6, (10, 10, 10), 0, (10, 10, 10)), 640, y,
              pop(t - t0 - 0.15, 0.3))
        if t >= tr:
            paste(st, mb.outlined(res, mb.font(mb.BALOO, 170, "ExtraBold"), col, 8, (10, 10, 10), 6,
                                  tuple(v // 2 for v in col)), 810, y, pop(t - tr, 0.3))
        elif t >= t0 + 0.3:
            q = 0.5 + 0.5 * math.sin((t - t0) * 9)
            paste(st, mb.outlined("?", mb.font(mb.BALOO, 150, "ExtraBold"), YEL, 8, (10, 10, 10), 6, (150, 95, 0)),
                  810, y, (0.9 + 0.1 * q) * pop(t - t0 - 0.3, 0.3))
        if t >= tv:
            paste(st, p4.pill(tag, col, 44), 975, y, pop(t - tv, 0.3), 1, -6)
            star_burst(st, t, tv, 810, y, col)


@lru_cache(None)
def chip_img(txt, col, size=60):
    f = mb.font(MONO, size)
    w = int(f.getlength(txt)) + size + 20
    h = int(size * 1.8)
    im = Image.new("RGBA", (w + 30, h + 30))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((15, 15, 15 + w, 15 + h), h // 3, fill=(16, 22, 36), outline=col, width=6)
    d.text((15 + w / 2, 15 + h / 2 + 2), txt, font=f, fill=WHITE, anchor="mm")
    return glow(im, col, 10)


def star_burst(st, t, t0, cx, cy, col=YEL):
    a = t - t0
    if not 0 <= a < 0.8:
        return
    for k in range(10):
        ang = k * math.pi / 5 + 0.3
        r = 160 * ease(a / 0.6)
        paste(st, glow(star4(int(16 * (1 - a / 0.8)) + 2), col, 6), cx + r * math.cos(ang), cy + r * math.sin(ang),
              1, 1 - a / 0.8)


GRID = {"hook": draw_hook, "trap": draw_trap}


# ------------------------------------------------------------------ glossy glowing editor + sparkles
_chrome0 = p4.editor_chrome


@lru_cache(None)
def editor_chrome():
    im = Image.new("RGBA", (W, H))
    edge = Image.new("RGBA", (W, H))
    ImageDraw.Draw(edge).rounded_rectangle((p4.EX0, p4.EY0, p4.EX1, p4.EY1), 26, outline=(80, 170, 255, 255), width=14)
    g = edge.filter(ImageFilter.GaussianBlur(22))
    g.putalpha(g.getchannel("A").point(lambda v: min(255, int(v * 1.9))))
    im.alpha_composite(g)
    im.alpha_composite(_chrome0())
    ring = Image.new("RGBA", (W, H))
    ImageDraw.Draw(ring).rounded_rectangle((p4.EX0 - 2, p4.EY0 - 2, p4.EX1 + 2, p4.EY1 + 2), 28,
                                           outline=(170, 220, 255, 255), width=3)
    im.alpha_composite(ring)
    return im


p4.editor_chrome = editor_chrome


def return_highlight(st, t):
    """glowing boxes on % and == while they are explained"""
    if not 5.2 <= t < 9.3:
        return
    f = mb.font(MONO, p4.CODE_FS)
    lay = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(lay)
    for pre, word, t0 in (("if n ", "%", 5.2), ("if n % 2 ", "==", 6.1)):
        if t >= t0:
            x0 = p4.EX0 + 110 + f.getlength(pre)
            y = p4.CODE_Y0 + 1 * p4.LH
            d.rounded_rectangle((x0 - 6, y - 46, x0 + f.getlength(word) + 6, y + 12), 10, outline=CYAN + (255,), width=4)
    al = ease((t - 5.2) / 0.25) * (1 - ease((t - 9.0) / 0.3))
    lay.putalpha(lay.getchannel("A").point(lambda v: int(v * al)))
    st.alpha_composite(glow(lay, CYAN, 10))


def editor_sparkles(fr, t):
    for cfg in p4.EDITOR.values():
        ok = cfg.get("ok")
        if ok is None or not ok <= t < ok + 1.4:
            continue
        a = t - ok
        rng = np.random.default_rng(int(ok * 10))
        for k in range(10):
            x = rng.uniform(p4.EX0 + 40, p4.EX1 - 40)
            y = rng.uniform(p4.TERM_Y0, p4.EY1 - 40) - 60 * a
            al = max(0.0, 1 - a / 1.4) * (0.6 + 0.4 * math.sin(a * 12 + k))
            paste(fr, glow(star4(int(10 + 12 * rng.random())), YEL, 6), x, y, 1, al)


def editor_focus(t, name):
    run = p4.EDITOR[name]["run"]
    q = ease((t - run + 0.2) / 0.5) if t >= run - 0.2 else 0.0
    return 860 + (p4.TERM_Y0 + 60 - 860) * q, 1.0


# ------------------------------------------------------------------ frame
def scene_at(t):
    k = max(j for j, (s0, _) in enumerate(SCENES) if t >= s0)
    return SCENES[k]


_end = []


@lru_cache(None)
def leak_mask():
    yy, xx = np.mgrid[0:H // 4, 0:W // 4].astype(np.float32)
    return (xx * 4 + yy * 4 * 0.6)


def cinematic(arr, t, s0):
    a = t - s0
    if s0 > 0 and a < 0.45:                       # light-leak sweep across the cut
        pos = -400 + (W + H * 0.6 + 800) * (a / 0.45)
        band = np.exp(-((leak_mask() - pos) / 260.0) ** 2)
        band = cv2.resize(band.astype(np.float32), (W, H))[..., None]
        arr = arr * (1 - band * 0.25) + band * np.array([255, 190, 110], np.float32) * 0.25
    if s0 > 0 and a < 0.2:                        # chromatic split on the punch-in
        k = int(10 * (1 - a / 0.2))
        arr[..., 0] = np.roll(arr[..., 0], k, axis=1)
        arr[..., 2] = np.roll(arr[..., 2], -k, axis=1)
    return arr


def lens_flare(fr, t, t0=0.9, cx=540, cy=785):
    a = t - t0
    if not 0 <= a < 0.9:
        return
    k = 1 - a / 0.9
    lay = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(lay)
    d.ellipse((cx - 90, cy - 90, cx + 90, cy + 90), fill=(200, 230, 255, int(170 * k)))
    d.rectangle((0, cy - 6, W, cy + 6), fill=(170, 215, 255, int(160 * k)))
    for j, (off, r) in enumerate(((-260, 40), (220, 26), (380, 60))):
        d.ellipse((cx + off - r, cy + off * 0.4 - r, cx + off + r, cy + off * 0.4 + r), fill=(120, 190, 255, int(70 * k)))
    fr.alpha_composite(lay.filter(ImageFilter.GaussianBlur(10)))


def frame(i, t=None):
    t = i / FPS if t is None else t
    if t >= END0:
        if not _end:
            es.static_layer = lambda: Image.new("RGBA", (W, H))
            es.mb.wood_frame = lambda *a, **k: None
            _end.append(1)
        fr = p4.background(t).copy()
        fr.alpha_composite(es.frame(min((t - END0) * es.DUR / END_DUR, es.DUR - 0.01)))
        arr = np.asarray(fr.convert("RGB")).astype(np.float32)
        arr = au.bloom(arr) * p4.vignette()
        arr = au.whip(cinematic(arr, t, END0), t - END0)
        return np.clip(arr, 0, 255).astype(np.uint8)
    s0, name = scene_at(t)
    st = Image.new("RGBA", (W, H))
    cy, z = 960, 1.0
    if name in p4.EDITOR:
        p4.draw_editor(st, t, name)
        return_highlight(st, t)
        cy, z = editor_focus(t, name)
    else:
        GRID[name](st, t)
        z = 1.0 + 0.04 * ease((t - s0) / 4)
    a = t - s0
    if s0 > 0 and a < 0.22:
        z *= 1 + 0.12 * (1 - ease(a / 0.22))
    M = cv2.getRotationMatrix2D((W / 2, cy), 0, z)
    M[1, 2] += 860 - cy
    stage = cv2.warpAffine(np.asarray(st), M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    fr = p4.background(t).copy()
    fr.alpha_composite(Image.fromarray(stage))
    lens_flare(fr, t, 1.7)
    if name == "error" and t >= ERR_T:
        paste(fr, mb.outlined("ERROR!", mb.font(mb.BALOO, 150, "ExtraBold"), RED, 10, (10, 10, 10), 8,
                              (120, 0, 0)), 540, 1170, pop(t - ERR_T, 0.25), 1, -6)
    editor_sparkles(fr, t)
    au.shockwave(fr, t, OK_T, 330, 940, rmax=200)
    au.shockwave(fr, t, 18.2, 810, 1020)
    au.shockwave(fr, t, 15.5, 810, 720, col=(255, 170, 60))
    p4.draw_mascot(fr, t)
    p4.draw_caption(fr, t)
    pill_t = p4.pill("PYTHON KI PATHSHALA • INTERVIEW Q #2", (0, 0, 0, 150), 28, YEL)
    fr.alpha_composite(pill_t, (W // 2 - pill_t.width // 2, 140))
    arr = np.asarray(fr.convert("RGB")).astype(np.float32)
    arr = cinematic(arr, t, s0)
    arr = au.whip(arr, t - s0) if s0 > 0 else arr
    arr = au.streak(arr, t, 1.7, 540, 785)
    arr = au.streak(arr, t, OK_T, 560, 940, col=(120, 255, 190))
    arr = au.streak(arr, t, 15.5, 810, 720, col=(255, 180, 80))
    arr = au.streak(arr, t, 18.2, 810, 1020, col=(120, 255, 190))
    if 0 <= t - ERR_T < 0.3:
        e_ = t - ERR_T
        arr = arr * (1 - 0.35 * (1 - e_ / 0.3)) + np.array([255, 30, 40]) * 0.35 * (1 - e_ / 0.3)
    for ts, amp in ((1.7, 12),):
        e_ = t - ts
        if 0 <= e_ < 0.3:
            arr = np.roll(arr, int(amp * math.sin(e_ * 80) * (1 - e_ / 0.3)), axis=1)
    arr = au.bloom(arr) * p4.vignette()
    arr += cv2.resize(p4.GRAIN[i % 5], (W, H), interpolation=cv2.INTER_NEAREST)[..., None]
    return np.clip(arr, 0, 255).astype(np.uint8)


# ------------------------------------------------------------------ audio
def shimmer(dur=0.8):
    n = int(dur * SR)
    tt = np.arange(n) / SR
    s = sum(np.sin(2 * np.pi * f0 * tt) for f0 in (1568, 1976, 2349, 3136))
    return s * np.sin(np.pi * tt / dur) * 0.07


def gear(dur):
    n = int(dur * SR)
    tt = np.arange(n) / SR
    clicks = (np.sin(2 * np.pi * 18 * tt) > 0.92).astype(float)
    return fx.filt(fx.noise(n, 31) * clicks, "bandpass", [1500, 6000]) * 0.5


def sfx_track():
    """aurora SFX pack: glassy typing, airy whooshes, sub impacts, bells and sparkles"""
    buf = np.zeros(int(TOTAL * SR) + SR)
    P, typ = aa.place, aa.type_run
    for k, (s0, _n) in enumerate(SCENES[1:] + [(END0, "end")]):
        P(buf, aa.whoosh(0.4, 10 + k), s0 - 0.35, 0.55)
    P(buf, aa.whoosh(0.5, 1), 0.0, 0.35)
    P(buf, aa.bubble(620), 0.05, 0.4)
    typ(buf, 0.1, len("Write a Python program"), 30, 1, 0.3)
    P(buf, aa.riser(0.7), 1.0, 0.35)
    P(buf, aa.impact(), 1.7, 0.75)
    P(buf, aa.sparkle(2), 1.7, 0.6)
    typ(buf, 1.5, len("to check even or odd"), 18, 2, 0.32)
    P(buf, aa.sparkle(4), 2.5, 0.45)
    P(buf, aa.bubble(480), 2.5, 0.45)
    P(buf, aa.bubble(560), 2.8, 0.4)
    P(buf, aa.bubble(660), 3.0, 0.4)
    for name, cfg in p4.EDITOR.items():
        for line in cfg["code"]:
            for s_, t0 in line:
                if t0 is not None:
                    typ(buf, t0, len(s_.strip()), p4.CODE_CPS, int(t0 * 7), 0.28)
        P(buf, aa.bubble(400), cfg["run"], 0.6)
        P(buf, aa.whoosh(0.25, 61), cfg["run"] - 0.1, 0.25)
        for txt, col, t0, user in cfg["term"]:
            P(buf, aa.key(int(t0 * 31)), t0, 0.25)
            if user:
                typ(buf, user[1], len(user[0]), p4.USER_CPS, int(t0 * 13), 0.45)
        P(buf, aa.bubble(330), cfg["enter"], 0.6)
        P(buf, aa.impact(), cfg["ok"], 0.55)
        P(buf, aa.success(), cfg["ok"], 0.7)
        P(buf, aa.sparkle(9), cfg["ok"] + 0.05, 0.5)
    P(buf, aa.chime(1046.5, 0.8), 5.2, 0.35)
    P(buf, aa.chime(1318.5, 0.8), 6.1, 0.35)
    typ(buf, 12.25, len("% KA MATLAB?"), 24, 77, 0.3)
    for k, (t0, _e, _r, col, tr, tv, _tag) in enumerate(TRAP):
        P(buf, aa.bubble(500 + 80 * k), t0, 0.5)
        P(buf, aa.riser(0.5), tr - 0.5, 0.2)
        P(buf, aa.impact(), tr, 0.4)
        P(buf, aa.chime(1568.0 if k else 1174.7, 1.0), tv, 0.5)
        P(buf, aa.sparkle(20 + k), tv, 0.45)
    for tr, txt, col in p4.REACT:
        P(buf, aa.bubble(700), tr, 0.35)
    q = END_DUR / es.DUR                       # end-screen beats, compressed like its picture
    P(buf, aa.sparkle(40), END0 + 0.1, 0.5)
    for k, t0 in enumerate(es.T_IN):
        P(buf, aa.bubble(520 + 90 * k), END0 + t0 * q, 0.5)
    P(buf, aa.key(5), END0 + es.T_LIKE * q, 0.8)
    P(buf, aa.chime(1318.5, 0.9), END0 + es.T_LIKE * q + 0.03, 0.45)
    P(buf, aa.key(6), END0 + es.T_SUB * q, 0.8)
    P(buf, aa.success(), END0 + es.T_SUB * q + 0.03, 0.55)
    P(buf, aa.bubble(600), END0 + es.T_NEXT * q, 0.4)
    return buf[: int(TOTAL * SR)]


def build_audio():
    os.makedirs(WORK, exist_ok=True)
    music = aa.music(TOTAL, drop=OK_T)
    fx.write_wav(os.path.join(WORK, "music.wav"), music)
    fx.write_wav(os.path.join(WORK, "sfx.wav"), sfx_track() * 0.8)
    out = os.path.join(WORK, "mix.wav")
    ins = ["-i", os.path.join(WORK, "music.wav"), "-i", os.path.join(WORK, "sfx.wav")]
    if os.path.exists(VOICE):                  # voice on top: music ducked under it, sfx a bit softer
        ins += ["-i", VOICE]
        fc = ("[0:a]loudnorm=I=-27:TP=-6,aformat=sample_rates=48000:channel_layouts=stereo[mus];"
              "[1:a]volume=0.6,aformat=sample_rates=48000:channel_layouts=stereo[sfx];"
              "[2:a]loudnorm=I=-15:TP=-2,aformat=sample_rates=48000:channel_layouts=stereo[vo];"
              "[mus][sfx][vo]amix=inputs=3:normalize=0,loudnorm=I=-14:TP=-1:LRA=9,aresample=48000[out]")
    else:
        fc = ("[0:a]loudnorm=I=-18:TP=-3,aformat=sample_rates=48000:channel_layouts=stereo[mus];"
              "[1:a]aformat=sample_rates=48000:channel_layouts=stereo[sfx];"
              "[mus][sfx]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1:LRA=9,aresample=48000[out]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", fc, "-map", "[out]",
                    "-t", f"{TOTAL:.3f}", out], check=True)
    return out


p4.OUT, p4.WORK, p4.TOTAL = OUT, WORK, TOTAL
p4.frame, p4.build_audio = frame, build_audio



# ------------------------------------------------------------------ aurora theme wiring
p4.vignette = au.vignette


if __name__ == "__main__":
    p4.main()
