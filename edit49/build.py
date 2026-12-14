#!/usr/bin/env python3
"""Bijli Ka Gyaan #8 (edit49) - 'Ghar me sabse zyada CURRENT kaun kheenchta hai?' Same cinematic countdown as #4-#7:
current drawn at 230 V (I = P / V): LED 9 W 0.04 A -> Pankha 75 W 0.33 A -> Fridge 150 W 0.65 A -> AC 1500 W 6.5 A
-> Geyser 2000 W 8.7 A. Each card shows the watts and 'W / 230 V ='; the meter and bars are log-scaled.
CTA: heavy loads need a 16 A socket and thicker wire. Built from a copy of edit48/build.py; earlier notes follow.
Bijli Ka Gyaan #7 (edit48) - 'Kitna CURRENT jaan le sakta hai?' Same cinematic countdown as #4-#6, ranking the
effect of AC (50 Hz) current through the body (approximate thresholds, hand-to-foot, as commonly quoted from IEC
60479): 1 mA jhunjhunahat -> 10 mA haath chipak jaata hai -> 30 mA RCCB trip level -> 50 mA saans/dil par asar ->
100 mA dil ruk sakta hai. Hook contrast: a 100 W bulb draws ~430 mA. CTA: get a 30 mA RCCB installed.
Built from a copy of edit47/build.py; earlier notes follow.
Bijli Ka Gyaan #6 (edit47) - 'Phone ko 1 SAAL charge karo = kitne rupaye?' Same cinematic countdown format as
#4/#5: the yearly electricity cost of 5 everyday things at Rs 8/unit. Phone (18 W, 1 h/din) Rs 53 -> LED bulb
(9 W, 6 h) Rs 160 -> Laptop (50 W, 6 h) Rs 880 -> Fridge (~1 unit/din) Rs 2,900 -> AC (~1200 W avg, 8 h x 120 din)
Rs 9,200. The meter fills on a log scale, the leaderboard bars are log-scaled too.
Built from a copy of edit46/build.py; earlier notes follow.
Bijli Ka Gyaan #5 (edit46) - 'Switch OFF nahi kiya? Chupke se bijli khane wale 5 CHOR' (standby power), same
format as #4: cinematic background, countdown sticker cards, a meter filling with units per month, stamp reveal,
leaderboard. Charger (empty) ~0 -> TV standby 1 -> Wi-Fi router 6 -> Set-top box 9 -> Inverter 22 unit/mahina.
Built from a copy of edit45/build.py; original #4 notes follow.
Bijli Ka Gyaan #4 - '1 UNIT bijli me kya-kya chalega?' (20 s). New look for the series: bright cream comic /
game-show style (thick black outlines, offset 'sticker' shadows, rotating sunburst) instead of the dark neon.
Hook: 1 UNIT = 1000 Watt x 1 ghanta. Then a 5-step countdown: each appliance card slams in, the '1 UNIT' battery
drains while a timer rolls up, and a stamp reveals how long one unit lasts (Geyser 30 min -> AC 40 min -> Press
1 ghanta -> Pankha 13 ghante -> LED 111 ghante = 4.5 din). A leaderboard of bars builds at the bottom; the CTA asks
which appliance eats the most power at home. Like / Share / big SUBSCRIBE page.
Usage: python3 edit45/build.py [preview FRAMES OUT]"""
import importlib.util
import math
import os
import subprocess
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")


def _load(name, path):
    sp = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m)
    return m


e43 = _load("e43", os.path.join(ROOT, "edit43", "build.py"))
cine = _load("cine49", os.path.join(HERE, "cine.py"))
b31, b = e43.b31, e43.b
fx, e5, font, pop_s, ease = b.fx, b.e5, b.font, b.pop_s, b.ease
MONT, BOLD = b.MONT, b.BOLD
INK, WHT, YEL = (20, 20, 24), (255, 255, 255), (255, 206, 0)
RED, ORG, BLU, GRN, PURP, CYAN = (240, 60, 60), (255, 140, 30), (40, 120, 255), (30, 190, 90), (130, 60, 255), (0, 190, 220)
CREAM, DOT, RAY = (255, 244, 220), (235, 214, 175), (255, 232, 170)
W, H, FPS, SR = 1080, 1920, 24, 48000
WORK = os.path.join(HERE, "work")
OUT = os.path.join(HERE, "output", "kaun-kitna-current-kheenchta-SHORT.mp4")

ITEMS = [  # emoji, name, watts, amps at 230 V, stamp, colour
    ("💡", "LED Bulb", 9, 0.04, "SIRF 0.04 A", YEL),
    ("🌀", "Pankha", 75, 0.33, "0.33 A", CYAN),
    ("🧊", "Fridge", 150, 0.65, "0.65 A", BLU),
    ("❄", "AC (1.5 ton)", 1500, 6.5, "6.5 A!", ORG),
    ("🔥", "Geyser", 2000, 8.7, "8.7 A! 🤯", RED),
]
USAGE = [f"{w} W ÷ 230 V =" for _, _, w, _, _, _ in ITEMS]
TITLES = [f"{w} W" for _, _, w, _, _, _ in ITEMS]
MAX_U = 8.7


def logfrac(v):
    """Position of v on a log scale from 0.02 A to MAX_U (bars and the meter)."""
    return max(0.06, math.log10(max(v, 0.02) / 0.02) / math.log10(MAX_U / 0.02))
S_ITEMS, ITEM = 50, 60                        # countdown starts, frames per appliance
FILL0, FILL1, STAMP = 10, 38, 40              # battery drain window and stamp reveal (frames into an item)
S_CTA = S_ITEMS + len(ITEMS) * ITEM           # 350
CLIP, OUTRO = 408, 72
ITEM_STARTS = None                              # per-item start frames (None = every ITEM from S_ITEMS)
STAMPS = None                                   # per-item stamp offsets (None = STAMP)
FILL_ENDS = None                                # per-item end of the battery drain (None = FILL1)
HOOK_EQ, HOOK_BILL, HOOK_TAG = 16, 26, 32       # hook: equation / bill line / series tag
CTA_PILL, CTA_C = 10, 18                        # CTA: villain pill / comment line
TOTAL = CLIP + OUTRO


def t(f):
    return f / FPS


def item_start(i):
    return ITEM_STARTS[i] if ITEM_STARTS else S_ITEMS + i * ITEM


def item_end(i):
    return item_start(i + 1) if i + 1 < len(ITEMS) else S_CTA


def stamp_at(i):
    return STAMPS[i] if STAMPS else STAMP


def fill_end(i):
    return FILL_ENDS[i] if FILL_ENDS else FILL1


def item_of(f):
    return max(k for k in range(len(ITEMS)) if f >= item_start(k))


# ------------------------------------------------------------------ drawing helpers
def F(s):
    return font(MONT, max(1, int(s)))


def stext(d, xy, s, size, fill, stroke=None, anchor="mm"):
    if size < 6:
        return
    d.text(xy, s, font=F(size), fill=fill, anchor=anchor, stroke_width=stroke if stroke is not None else max(4, int(size / 9)),
           stroke_fill=INK)


def sticker(d, box, fill, r=34, sh=16, w=8):
    x0, y0, x1, y1 = box
    d.rounded_rectangle((x0 + sh, y0 + sh, x1 + sh, y1 + sh), r, fill=INK + (255,))
    d.rounded_rectangle(box, r, fill=fill + (255,), outline=INK + (255,), width=w)


def fit(d, s, size, maxw):
    return min(size, size * maxw / max(1, d.textlength(s, font=F(size))))


def emoji_txt(lay, d, x, y, s, size, fill, em=None, anchor="mm"):
    """Sticker text centred on x with an optional emoji after it."""
    if size < 6:
        return
    es = int(size * 1.0) if em else 0
    tw = d.textlength(s, font=F(size))
    cx = x - (es + 12) / 2 if em else x
    stext(d, (cx, y), s, size, fill)
    if em:
        lay.alpha_composite(e5.emoji(em, es), (int(cx + tw / 2 + 12), int(y - es * 0.55)))


def emoji_fit(em, size):
    """Emoji scaled so its larger side is `size` (some, like the battery, are tall)."""
    im = e5.emoji(em, size)
    if im.height > im.width:
        im = im.resize((max(1, int(im.width * size / im.height)), size), Image.LANCZOS)
    return im


def background(f):
    im = Image.new("RGBA", (W, H), CREAM + (255,))
    d = ImageDraw.Draw(im)
    cx, cy, R = W / 2, 760, 2400
    rot = f * 0.6
    for k in range(18):                                     # slowly turning comic sunburst
        a0, a1 = math.radians(rot + k * 20), math.radians(rot + k * 20 + 10)
        d.polygon([(cx, cy), (cx + R * math.cos(a0), cy + R * math.sin(a0)), (cx + R * math.cos(a1), cy + R * math.sin(a1))],
                  fill=RAY + (255,))
    for y in range(20, H, 44):                              # halftone dots
        for x in range(20 + (y // 44 % 2) * 22, W, 44):
            d.ellipse((x - 4, y - 4, x + 4, y + 4), fill=DOT + (255,))
    return im


def badge(lay, d):
    d.rounded_rectangle((W - 396, 40, W - 30, 104), 32, fill=INK + (255,))
    d.rounded_rectangle((W - 406, 30, W - 40, 94), 32, fill=WHT + (255,), outline=INK + (255,), width=5)
    d.text((W - 196, 62), "The IOT Engineer", font=F(30), fill=INK, anchor="mm")
    lay.alpha_composite(e5.emoji("⚡", 44), (W - 394, 40))


def battery(lay, x, y, w, h, level, label="1 UNIT"):
    d = ImageDraw.Draw(lay)
    sticker(d, (x, y, x + w, y + h), WHT, r=30, sh=12, w=8)
    d.rounded_rectangle((x + w + 4, y + h * 0.3, x + w + 34, y + h * 0.7), 10, fill=INK + (255,))
    col = RED if level > 0.6 else (ORG if level > 0.25 else GRN)
    if level > 0.01 and h > 50 and (w - 36) * level > 40:
        d.rounded_rectangle((x + 18, y + 18, x + 18 + (w - 36) * level, y + h - 18), 18, fill=col + (255,))
    stext(d, (x + w / 2, y + h / 2), label, h * 0.36, WHT, stroke=6)


def fmt_time(a):
    """Amperes (kept the #4 name so the shared code paths stay the same)."""
    return f"{a:.2f} A" if a < 1 else f"{a:.1f} A"


def appliance_card(f, i):
    """Card layer (820x600) for appliance i, already offset/rotated by its entry/exit motion."""
    em, name, watts, hrs, stamp, col = ITEMS[i]
    a = f - item_start(i)
    lay = Image.new("RGBA", (900, 700))
    d = ImageDraw.Draw(lay)
    sticker(d, (20, 20, 860, 640), WHT, r=40, sh=20, w=10)
    d.rounded_rectangle((30, 30, 850, 150), 32, fill=col + (255,))
    d.line((30, 150, 850, 150), fill=INK, width=10)
    stext(d, (440, 90), name, fit(d, name, 74, 740), WHT, stroke=7)
    bob = 8 * math.sin(f * 0.35)
    ei = emoji_fit(em, 290)
    lay.alpha_composite(ei, (int(220 - ei.width / 2), int(215 + bob + (290 - ei.height) / 2)))
    d = ImageDraw.Draw(lay)
    sticker(d, (430, 250, 810, 380), YEL, r=40, sh=10, w=7)
    stext(d, (620, 315), TITLES[i], fit(d, TITLES[i], 76, 340), INK, stroke=0)
    ut = USAGE[i]
    d.text((620, 450), ut, font=F(min(34, 34 * 380 / d.textlength(ut, font=F(34)))), fill=INK, anchor="mm")
    u = ease((a - FILL0) / (fill_end(i) - FILL0))
    shown = hrs * u
    stext(d, (620, 540), fmt_time(shown) if u > 0 else "...", 66, col, stroke=6)
    if a >= stamp_at(i):                                   # rubber-stamp reveal
        s = pop_s(a - stamp_at(i), 6)
        st = Image.new("RGBA", (700, 200))
        sd = ImageDraw.Draw(st)
        size = fit(sd, stamp, 96, 560)
        sd.rounded_rectangle((20, 30, 680, 170), 30, fill=(255, 255, 255, 230), outline=RED + (255,), width=12)
        stext(sd, (350, 100), stamp.replace(" 🤯", ""), size, RED, stroke=0)
        if "🤯" in stamp:
            st.alpha_composite(e5.emoji("🤯", 90), (590, 6))
        st = st.rotate(-8, expand=True, resample=Image.BICUBIC)
        if s > 0.02:
            st = st.resize((max(1, int(st.width * s)), max(1, int(st.height * s))), Image.LANCZOS)
            lay.alpha_composite(st, (int(450 - st.width / 2 + 20), int(560 - st.height / 2)))
    ang = 2.5 * math.sin(f * 0.15 + i)
    return lay.rotate(ang, resample=Image.BICUBIC)


def leaderboard(lay, x0, y0, rowh, n, scale=1.0, hi=None, txt=INK):
    d = ImageDraw.Draw(lay)
    maxw = 520 * scale
    for k in range(n):
        em, name, watts, hrs, stamp, col = ITEMS[k]
        y = y0 + k * rowh
        ei = emoji_fit(em, int(rowh * 0.72))
        lay.alpha_composite(ei, (int(x0 + (rowh * 0.72 - ei.width) / 2), int(y + rowh * 0.1)))
        d = ImageDraw.Draw(lay)
        w = maxw * logfrac(hrs)
        bx = x0 + rowh * 0.95
        d.rounded_rectangle((bx + 6, y + rowh * 0.2 + 6, bx + w + 6, y + rowh * 0.82 + 6), 14, fill=INK + (255,))
        d.rounded_rectangle((bx, y + rowh * 0.2, bx + w, y + rowh * 0.82), 14, fill=col + (255,), outline=INK + (255,), width=5)
        stext(d, (bx + w + 22, y + rowh * 0.52), fmt_time(hrs), rowh * 0.42, txt, stroke=0 if txt == INK else 4, anchor="lm")


# ------------------------------------------------------------------ frames
SCENES = ["hook", "led", "fan", "fridge", "ac", "geyser", "cta"]


def scene_bg(f):
    """Cinematic background: palette per scene, cross-fading over 10 frames at each scene start."""
    starts = [0] + [item_start(k) for k in range(len(ITEMS))] + [S_CTA]
    k = max(j for j in range(len(starts)) if f >= starts[j])
    a = f - starts[k]
    if k > 0 and a < 10:
        return cine.frame_bg(f, SCENES[k], SCENES[k - 1], a / 10)
    return cine.frame_bg(f, SCENES[k])


def frame(f):
    im = scene_bg(f)
    lay = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(lay)
    if f < S_ITEMS:                                       # hook: what is 1 unit?
        emoji_txt(lay, d, W / 2, 230, "Sabse zyada CURRENT", 80 * pop_s(f, 5), YEL)
        emoji_txt(lay, d, W / 2, 340, "kaun kheenchta hai?", 80 * pop_s(f - 3, 5), WHT, "🤔" if f > 8 else None)
        s = pop_s(f - 6, 7)
        s *= 1 + 0.03 * math.sin(f * 0.25) * (f > 14)
        if s > 0.3:                                       # plug + ghost sticker
            sz = int(300 * s)
            d = ImageDraw.Draw(lay)
            sticker(d, (W / 2 - 260 * s, 760 - 200 * s, W / 2 + 260 * s, 760 + 200 * s), WHT, r=50, sh=18, w=10)
            pe = emoji_fit("⚡", sz)
            lay.alpha_composite(pe, (int(W / 2 - sz * 0.6 - pe.width / 2), int(760 - pe.height / 2)))
            g = int(sz * 0.8)
            lay.alpha_composite(e5.emoji("🏠", g), (int(W / 2 + 10), int(760 - g / 2 - 20 * math.sin(f * 0.2))))
        d = ImageDraw.Draw(lay)
        if f >= HOOK_EQ:
            u = pop_s(f - HOOK_EQ, 6)
            sticker(d, (90, 1020, 990, 1160), WHT, r=40)
            stext(d, (540, 1090), "Current = Watt ÷ 230 Volt", fit(d, "Current = Watt ÷ 230 Volt", 60, 820) * u, INK, stroke=0)
        if f >= HOOK_BILL:
            emoji_txt(lay, d, W / 2, 1240, "Aur kitne Amp ka MCB chahiye?", 46 * pop_s(f - HOOK_BILL, 5), WHT, "⚡")
        if f >= HOOK_TAG:
            d = ImageDraw.Draw(lay)
            u = pop_s(f - HOOK_TAG, 6)
            sticker(d, (W / 2 - 280 * u, 1320, W / 2 + 280 * u, 1420), PURP, r=50, sh=10, w=6)
            if u > 0.9:
                stext(d, (W / 2, 1370), "Bijli Ka Gyaan #8", 48, WHT, stroke=0)
    elif f < S_CTA:
        i = item_of(f)
        a = f - item_start(i)
        stext(d, (W / 2, 205), "Kitna CURRENT kheenchta hai?", fit(d, "Kitna CURRENT kheenchta hai?", 64, 960), YEL)
        num = len(ITEMS) - i                               # countdown #5 .. #1
        sticker(d, (40, 270, 190, 380), INK, r=30, sh=8, w=6)
        stext(d, (115, 325), f"#{num}", 62, YEL, stroke=0)
        card = appliance_card(f, i)
        x_in = 1100 * (1 - ease(a / 8)) if a < 8 else 0
        e_ = item_end(i) - item_start(i) - 8
        x_out = -1100 * ease((a - e_) / 8) if a >= e_ else 0
        lay.alpha_composite(card, (int(90 + x_in + x_out), 330))
        lvl = logfrac(ITEMS[i][3]) * ease((a - FILL0) / (fill_end(i) - FILL0))
        battery(lay, 200, 1060, 640, 170, lvl, label="AMPERE")
        n_ = i + (1 if a >= stamp_at(i) else 0)
        if n_:
            pnl = Image.new("RGBA", (W, H))
            ImageDraw.Draw(pnl).rounded_rectangle((40, 1280, 1040, 1290 + 80 * n_ + 10), 28, fill=(0, 0, 0, 150))
            lay.alpha_composite(pnl)
        leaderboard(lay, 70, 1290, 80, n_, txt=WHT)
    else:                                                 # CTA: full leaderboard + question
        a = f - S_CTA
        emoji_txt(lay, d, W / 2, 220, "Aapke geyser ka MCB", 70 * pop_s(a, 5), YEL)
        emoji_txt(lay, d, W / 2, 320, "kitne AMP ka hai?", 76 * pop_s(a - 2, 5), YEL, "👇" if a > 6 else None)
        d = ImageDraw.Draw(lay)
        sticker(d, (50, 420, 1030, 1330), WHT, r=44, sh=20, w=10)
        stext(d, (540, 490), "230 V par current (Ampere)", 46, INK, stroke=0)
        leaderboard(lay, 90, 560, 150, len(ITEMS), scale=0.8)
        u = ease((a - CTA_PILL) / 6)
        if u > 0:
            d = ImageDraw.Draw(lay)
            bw = 900 * u
            sticker(d, (W / 2 - bw / 2, 1420, W / 2 + bw / 2, 1530), GRN, r=55, sh=12, w=7)
            if u > 0.9:
                stext(d, (W / 2, 1475), "Geyser/AC = 16A socket + mota taar!", 40, WHT, stroke=0)
        if a > CTA_C:
            emoji_txt(lay, d, W / 2, 1620, "Comment karo apna jawab", 44 * pop_s(a - CTA_C, 5), WHT, "💬")
    d = ImageDraw.Draw(lay)
    badge(lay, d)
    im.alpha_composite(lay)
    out = np.array(im.convert("RGB"))
    hits = [0, S_CTA] + [item_start(k) + stamp_at(k) for k in range(len(ITEMS))]
    for s_ in hits:
        a = f - s_
        if 0 <= a < 5:
            out = b.zoom(out, 1 + 0.06 * (1 - a / 5) ** 2)
    b.rainbow_bar(out, int(W * (f + 1) / TOTAL))
    return out


# ------------------------------------------------------------------ audio
def music(total):
    """Bouncy 120 BPM game-show loop: square lead, pulse arps, tri bass, kick/snare."""
    bpm, n = 120, int(total * SR)
    beat = 60 / bpm
    out = np.zeros(n)
    prog = [(196.0, [392.0, 493.9, 587.3]), (220.0, [440.0, 523.3, 659.3]), (174.6, [349.2, 440.0, 523.3]),
            (196.0, [392.0, 493.9, 587.3])]
    melody = [587, 659, 784, 0, 659, 587, 523, 587, 659, 0, 523, 440, 494, 523, 587, 0]
    k = 0
    while k * beat < total:
        t0 = k * beat
        bar, pos = divmod(k, 4)
        root, ch = prog[bar % 4]
        for s in range(2):
            fx.place(out, b.sq(ch[(pos * 2 + s) % 3], beat / 2 * 0.8, 0.25, 0.08), t0 + s * beat / 2, 1.0)
        m = melody[k % len(melody)]
        if m:
            fx.place(out, b.sq(m, beat * 0.7, 0.5, 0.11), t0, 1.0)
        fx.place(out, fx.synth_note(root / 2, beat * 0.9, "tri", 2, 900) * 0.45, t0, 1.0)
        nz = int(0.06 * SR)
        if pos in (0, 2):
            fx.place(out, fx.filt(fx.noise(nz, k), "lowpass", 250) * np.exp(-np.arange(nz) / SR * 50) * 1.6, t0, 1.0)
        else:
            fx.place(out, fx.filt(fx.noise(nz, k + 9), "bandpass", [1500, 6000]) * np.exp(-np.arange(nz) / SR * 35) * 0.6, t0, 1.0)
        k += 1
    return out / np.max(np.abs(out)) * 0.9


def tick():
    n = int(0.03 * SR)
    return np.sin(2 * np.pi * 2400 * np.arange(n) / SR) * np.exp(-np.arange(n) / SR * 160)


def build_audio():
    os.makedirs(WORK, exist_ok=True)
    total = TOTAL / FPS
    fx.write_wav(os.path.join(WORK, "music.wav"), music(total + 0.05))
    buf = np.zeros(int((total + 0.05) * SR))
    P = fx.place
    P(buf, fx.boom()[: int(0.5 * SR)], 0.0, 0.45)
    P(buf, fx.pop(), t(6), 0.5)
    P(buf, fx.pop(), t(HOOK_EQ), 0.4)
    P(buf, b.ok_beep(), t(HOOK_TAG), 0.4)
    for i in range(len(ITEMS)):
        s0 = item_start(i)
        P(buf, fx.whoosh(0.3, i + 3) * 0.7, max(0, t(s0) - 0.1), 0.45)
        for k in range(FILL0, fill_end(i), 2):                              # timer ticking while the battery drains
            P(buf, tick(), t(s0 + k), 0.35)
        P(buf, fx.boom()[: int(0.35 * SR)], t(s0 + stamp_at(i)), 0.55)  # stamp
        P(buf, fx.ding(), t(s0 + stamp_at(i)), 0.4)
    P(buf, fx.whoosh(0.3, 21) * 0.7, t(S_CTA) - 0.1, 0.45)
    P(buf, b.fanfare8()[: int(0.9 * SR)] * 0.5, t(S_CTA + CTA_PILL), 0.4)
    P(buf, fx.whoosh(0.4, 5) * 0.6, t(CLIP) - 0.2, 0.45)
    for a_ in b31.BTN_POP:
        P(buf, fx.pop(), t(CLIP + a_), 0.35)
    for a_ in b31.BTN_PRESS:
        P(buf, b.ok_beep()[: int(0.09 * SR)] * 0.6, t(CLIP + a_), 0.4)
    P(buf, fx.ding(), t(CLIP + b31.BTN_PRESS[2] + 1), 0.5)
    fx.write_wav(os.path.join(WORK, "sfx.wav"), buf)
    fc = ("[0:a]loudnorm=I=-21:TP=-3,aformat=sample_rates=48000:channel_layouts=stereo[m];"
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
            fr = b31.outro(f - CLIP, last, "Naya fact pata chala?", badge=e43.badge, dim=0.45, sub_big=True)
            if f - CLIP < 4:
                k = 1 - (f - CLIP) / 4
                fr = b.zoom(cv2.GaussianBlur(fr, (0, 0), 1 + 18 * k), 1 + 0.05 * k)
        enc.stdin.write(np.ascontiguousarray(fr).tobytes())
    enc.stdin.close()
    enc.wait()
    print("wrote", OUT)


if __name__ == "__main__":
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
