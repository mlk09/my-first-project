#!/usr/bin/env python3
"""Bijli Ka Gyaan #3 - 'MCB baar-baar trip kyun hota hai?' (20 s 2D neon explainer). A 16 A MCB guards the circuit.
Reason 1 OVERLOAD: appliances switch on one by one (bulb, TV, fan, geyser, heater), the current meter climbs past
16 A, the wire heats up, the bimetal strip bends and after a moment the MCB trips. Reason 2 SHORT CIRCUIT: a damaged
cable, live touches neutral, the current shoots up and the MCB trips instantly. Safety: never fit a bigger MCB (the
wire overheats) - share the load / get the wiring checked. CTA + Like / Share / big SUBSCRIBE page.
Usage: python3 edit44/build.py [preview FRAMES OUT]"""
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
b31, j2d, b = e43.b31, e43.j2d, e43.b
fx, e5, font, pop_s, ease, head = b.fx, b.e5, b.font, b.pop_s, b.ease, b.head
chip, glow, badge = e43.chip, e43.glow, e43.badge
MONT, BOLD, INK, WHT, YEL, CYAN, GRN = b.MONT, b.BOLD, b.INK, b.WHT, b.YEL, b.CYAN, b.GRN
RED, ORG, BLU, PURP = (255, 70, 70), (255, 150, 40), (70, 140, 255), (130, 60, 255)
W, H, FPS, SR = 1080, 1920, 24, 48000
WORK = os.path.join(HERE, "work")
OUT = os.path.join(HERE, "output", "mcb-trip-kyun-hota-hai-SHORT.mp4")
S_GUARD, S_OVER, S_SHORT, S_FIX, S_CTA = 48, 110, 210, 300, 360
APP_GAP = 10                                    # frames between appliances switching on
OVER_TRIP = S_OVER + 5 * APP_GAP + 34           # overload trips a moment after the current passes 16 A
SHORT_AT = S_SHORT + 40                         # live touches neutral
CLIP, OUTRO = 408, 72
HOOK_TRIP = 14                                  # MCB trips in the hook
APP_ON = None                                   # per-appliance switch-on offsets from S_OVER (None = every APP_GAP)
SHORT_CLOSE = 40                                # frames for the conductors to close in (gap animation)
FIX2 = 18                                       # second (fix) card delay
SHORT_TRIP = 3                                  # frames from contact to the MCB tripping
CTA_Q = 0                                       # 'Aapka MCB...' question delay; before it the header warns about bypass
TOTAL = CLIP + OUTRO
LIMIT = 16.0
APPS = [("💡", "Bulb", 0.4), ("📺", "TV", 0.8), ("🌀", "Fan", 0.4), ("🚿", "Geyser", 9.0), ("🔥", "Heater", 9.0)]


def t(f):
    return f / FPS


# ------------------------------------------------------------------ MCB + meter
def mcb(lay, x, y, s, on, f, trip_flash=0.0):
    d = ImageDraw.Draw(lay)
    if trip_flash > 0:
        glow(lay, (x - 60 * s, y - 60 * s, x + 280 * s, y + 440 * s), (255, 80, 80), 40 * s, ell=False)
        d = ImageDraw.Draw(lay)
    d.rounded_rectangle((x, y, x + 220 * s, y + 380 * s), int(24 * s), fill=(238, 238, 242, 255), outline=(140, 145, 160, 255), width=int(6 * s))
    d.rectangle((x + 20 * s, y + 20 * s, x + 200 * s, y + 70 * s), fill=(200, 204, 214, 255))
    d.text((x + 110 * s, y + 45 * s), "MCB  C16", font=font(MONT, int(34 * s)), fill=INK, anchor="mm")
    d.rounded_rectangle((x + 60 * s, y + 110 * s, x + 160 * s, y + 290 * s), int(16 * s), fill=(60, 64, 76, 255))
    ty = y + (120 if on else 200) * s
    d.rounded_rectangle((x + 72 * s, ty, x + 148 * s, ty + 80 * s), int(12 * s), fill=((60, 200, 90) if on else (230, 50, 60)) + (255,))
    d.text((x + 110 * s, y + 330 * s), "ON" if on else "TRIP!", font=font(MONT, int(42 * s)), fill=(GRN if on else RED), anchor="mm",
           stroke_width=int(3 * s), stroke_fill=(0, 0, 0))


def meter(lay, cx, cy, R, amps, peak=40.0):
    d = ImageDraw.Draw(lay)
    d.pieslice((cx - R, cy - R, cx + R, cy + R), 180, 360, fill=(14, 18, 28, 255), outline=(120, 125, 140, 255), width=6)
    lim = 180 + 180 * LIMIT / peak
    d.arc((cx - R + 18, cy - R + 18, cx + R - 18, cy + R - 18), 180, lim, fill=GRN + (255,), width=22)
    d.arc((cx - R + 18, cy - R + 18, cx + R - 18, cy + R - 18), lim, 360, fill=RED + (255,), width=22)
    a = math.radians(180 + 180 * min(amps, peak) / peak)
    d.line((cx, cy, cx + (R - 40) * math.cos(a), cy + (R - 40) * math.sin(a)), fill=WHT + (255,), width=10)
    d.ellipse((cx - 18, cy - 18, cx + 18, cy + 18), fill=WHT + (255,))
    col = RED if amps > LIMIT else GRN
    txtv = f"{amps:.0f} A" if amps < 100 else "500+ A!"
    d.text((cx, cy + 50), txtv, font=font(MONT, 64), fill=col, anchor="mm", stroke_width=4, stroke_fill=(0, 0, 0))
    d.text((cx, cy + 108), f"Limit: {LIMIT:.0f} A", font=font(BOLD, 34), fill=(200, 210, 230), anchor="mm")


def wire(lay, pts, heat, f):
    """Current-carrying wire; heat 0..1 turns it from yellow to glowing red."""
    col = tuple(int(a + (b_ - a) * heat) for a, b_ in zip((255, 220, 80), (255, 60, 40)))
    g = Image.new("RGBA", lay.size)
    ImageDraw.Draw(g).line(pts, fill=col + (200,), width=int(22 + 20 * heat))
    lay.alpha_composite(g.filter(ImageFilter.GaussianBlur(10 + 10 * heat)))
    d = ImageDraw.Draw(lay)
    d.line(pts, fill=(30, 30, 34, 255), width=12)
    d.line(pts, fill=col + (255,), width=5)
    for k in range(10):                                    # flowing charges
        u = (f * (0.02 + 0.03 * heat) + k / 10) % 1
        x = pts[0][0] + (pts[-1][0] - pts[0][0]) * u
        y = pts[0][1] + (pts[-1][1] - pts[0][1]) * u
        d.ellipse((x - 8, y - 8, x + 8, y + 8), fill=col + (255,))


# ------------------------------------------------------------------ scenes
def app_on():
    return APP_ON or [i * APP_GAP for i in range(len(APPS))]


def overload_state(f):
    n_on = sum(1 for o in app_on() if f >= S_OVER + o)
    amps = sum(a for _, _, a in APPS[:n_on])
    tripped = f >= OVER_TRIP
    return n_on, (0.0 if tripped else amps), tripped


def scene_guard(lay, f):
    a = f - S_GUARD
    mcb(lay, 110, 640, 1.25, True, f)
    wire(lay, [(385, 800), (1040, 800)], 0.0, f)
    meter(lay, 680, 1240, 260, 2.0 + 0.3 * math.sin(f * 0.3))
    d = ImageDraw.Draw(lay)
    if a > 8:
        lay.alpha_composite(e5.emoji("👮", 150), (720, 600))
        chip(d, 795, 1460, "Limit se zyada current = TRIP", YEL, 40)


def scene_overload(lay, f):
    n_on, amps, tripped = overload_state(f)
    heat = 0.0 if tripped else max(0.0, min(1.0, (amps - 8) / 12))
    mcb(lay, 60, 560, 1.0, not tripped, f, trip_flash=1.0 if tripped and f < OVER_TRIP + 10 else 0.0)
    wire(lay, [(280, 700), (1060, 700)], heat, f)
    d = ImageDraw.Draw(lay)
    for i, (em, name, amp) in enumerate(APPS):              # appliances along the wire
        x = 330 + i * 150
        on = i < n_on and not tripped
        if on:
            glow(lay, (x - 10, 760, x + 120, 890), (255, 210, 90), 20)
        im = e5.emoji(em, 110)
        if not on:
            im = Image.fromarray((np.array(im) * np.array([0.35, 0.35, 0.35, 1])).astype(np.uint8))
        lay.alpha_composite(im, (x, 770))
        d = ImageDraw.Draw(lay)
        d.line((x + 55, 700, x + 55, 770), fill=(120, 120, 130, 255), width=4)
        d.text((x + 55, 905), name, font=font(MONT, 28), fill=WHT if on else (130, 135, 150), anchor="mm")
        d.text((x + 55, 942), f"{amp:g} A", font=font(BOLD, 26), fill=YEL if on else (110, 115, 130), anchor="mm")
    meter(lay, 540, 1260, 260, amps)
    # bimetal strip that bends with heat
    d = ImageDraw.Draw(lay)
    bx, by = 860, 1060
    d.text((bx, by - 40), "Bimetal strip", font=font(BOLD, 30), fill=(200, 210, 230), anchor="mm")
    bend = (1.0 if tripped else heat) * 60
    pts = [(bx - 90 + 180 * k / 10, by + bend * (k / 10) ** 2) for k in range(11)]
    d.line(pts, fill=(255, 150, 60, 255), width=14)
    d.line([(p[0], p[1] + 12) for p in pts], fill=(200, 200, 210, 255), width=10)


def scene_short(lay, f):
    a = f - S_SHORT
    hit = f >= SHORT_AT
    tripped = f >= SHORT_AT + SHORT_TRIP
    mcb(lay, 60, 560, 1.0, not tripped, f, trip_flash=1.0 if tripped and f < SHORT_AT + SHORT_TRIP + 11 else 0.0)
    d = ImageDraw.Draw(lay)
    gap = 80 * (1 - ease(a / SHORT_CLOSE))                             # damaged section: the two conductors close in
    yL, yN = 760 - gap / 2 - 20, 820 + gap / 2 + 20
    yL = min(yL, 780 - 4) if not hit else 784
    yN = max(yN, 800) if not hit else 796
    d.line((280, 700, 600, 700, 640, yL, 820, yL, 860, 700, 1060, 700), fill=RED + (255,), width=12)
    d.line((280, 880, 600, 880, 640, yN, 820, yN, 860, 880, 1060, 880), fill=BLU + (255,), width=12)
    d.rounded_rectangle((620, 740, 840, 840), 30, outline=(255, 210, 80, 255), width=4)
    d.text((730, 960), "Kata hua taar", font=font(BOLD, 34), fill=(255, 210, 120), anchor="mm")
    d.text((300, 660), "LIVE", font=font(MONT, 30), fill=RED, anchor="lm")
    d.text((300, 920), "NEUTRAL", font=font(MONT, 30), fill=BLU, anchor="lm")
    if hit and f < SHORT_AT + max(16, SHORT_TRIP):
        rng = np.random.default_rng(f)
        g = Image.new("RGBA", lay.size)
        gd = ImageDraw.Draw(g)
        for k in range(16):
            ang = rng.uniform(0, 2 * math.pi)
            r = rng.uniform(40, 170)
            gd.line((730, 790, 730 + r * math.cos(ang), 790 + r * math.sin(ang)), fill=(255, 240, 150, 255), width=6)
        lay.alpha_composite(g.filter(ImageFilter.GaussianBlur(4)))
        lay.alpha_composite(g)
    amps = 0.0 if tripped else (2.0 if not hit else 600.0)
    if hit and not tripped:
        amps = 600.0
    meter(lay, 540, 1290, 260, amps if not (hit and f < SHORT_AT + SHORT_TRIP) else 600.0)


def scene_fix(lay, f):
    a = f - S_FIX
    d = ImageDraw.Draw(lay)
    for i, (x0, col, em, l1, l2, at) in enumerate(((60, RED, "🔥", "Bada MCB (32A) lagaya?", "Taar garam = AAG ka khatra!", 0),
                                                    (60, GRN, "👷", "Load baanto, wiring check", "karao electrician se", FIX2))):
        u = pop_s(a - at, 6)
        if u <= 0.05:
            continue
        y0 = 600 + i * 460
        w_, h_ = 960 * u, 400 * u
        d.rounded_rectangle((W / 2 - w_ / 2, y0, W / 2 + w_ / 2, y0 + h_), 40, fill=((40, 10, 14) if i == 0 else (8, 36, 20)) + (240,), outline=col + (255,), width=8)
        if u > 0.9:
            lay.alpha_composite(e5.emoji("❌" if i == 0 else "✅", 100), (110, y0 + 40))
            lay.alpha_composite(e5.emoji(em, 150), (W - 260, y0 + 200))
            d = ImageDraw.Draw(lay)
            d.text((240, y0 + 90), l1, font=font(MONT, 46), fill=WHT, anchor="lm")
            d.text((240, y0 + 160), l2, font=font(MONT, 40), fill=col, anchor="lm")


def frame(f):
    im = Image.fromarray(np.clip(j2d.background(0), 0, 255).astype(np.uint8)).convert("RGBA")
    lay = Image.new("RGBA", (W, H))
    if f < S_GUARD:
        tr = f >= HOOK_TRIP
        mcb(lay, W / 2 - 220, 640, 2.0, not tr, f, trip_flash=1.0 if HOOK_TRIP <= f < HOOK_TRIP + 12 else 0.0)
        if HOOK_TRIP <= f < HOOK_TRIP + 10:
            rng = np.random.default_rng(f)
            dd = ImageDraw.Draw(lay)
            for k in range(14):
                ang = rng.uniform(0, 2 * math.pi)
                r = rng.uniform(60, 220)
                dd.line((W / 2, 1000, W / 2 + r * math.cos(ang), 1000 + r * math.sin(ang)), fill=(255, 240, 150, 255), width=6)
    elif f < S_OVER:
        scene_guard(lay, f)
    elif f < S_SHORT:
        scene_overload(lay, f)
    elif f < S_FIX:
        scene_short(lay, f)
    elif f < S_CTA:
        scene_fix(lay, f)
    else:
        mcb(lay, W / 2 - 220, 640, 2.0, (f // 12) % 2 == 0, f)
    im.alpha_composite(lay)
    sh = Image.new("L", (1, H))
    sh.putdata([int(190 * max(0, 1 - y_ / 400)) for y_ in range(H)])
    top = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    top.putalpha(sh.resize((W, H)))
    im.alpha_composite(top)
    lay = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(lay)
    badge(lay, d)
    d = ImageDraw.Draw(lay)
    if f < S_GUARD:
        head(lay, d, "MCB baar-baar trip kyun?", 185, 76, YEL, "😤", 1 + 0.03 * math.sin(f * 0.6))
        head(lay, d, "Bijli Ka Gyaan #3", 290, 56, CYAN, "⚡", pop_s(f - 8, 5))
    elif f < S_OVER:
        head(lay, d, "MCB = Bijli ka chowkidar", 200, 74, WHT, "👮", pop_s(f - S_GUARD, 5))
    elif f < S_SHORT:
        head(lay, d, "Reason 1: OVERLOAD", 200, 86, ORG, "🔥", pop_s(f - S_OVER, 5))
        d.text((W / 2, 300), "Ek saath bahut saare appliances" if f < OVER_TRIP else "Garam strip mudi → MCB TRIP!",
               font=font(BOLD, 44), fill=(210, 220, 240), anchor="mm")
    elif f < S_FIX:
        head(lay, d, "Reason 2: SHORT CIRCUIT", 200, 78, RED, "⚡", pop_s(f - S_SHORT, 5))
        d.text((W / 2, 300), "Live + Neutral takraye → TURANT trip!" if f >= SHORT_AT else "Taar ka cover phat gaya...",
               font=font(BOLD, 44), fill=(210, 220, 240), anchor="mm")
    elif f < S_CTA:
        head(lay, d, "Toh kya karein?", 200, 96, YEL, "🤔", pop_s(f - S_FIX, 5))
    else:
        if f < S_CTA + CTA_Q:
            head(lay, d, "Kabhi BYPASS mat karo!", 190, 76, RED, "🚫", pop_s(f - S_CTA, 5))
        else:
            head(lay, d, "Aapka MCB kitni baar trip hota hai?", 190, 60, YEL, "👇", pop_s(f - S_CTA - CTA_Q, 5))
        v = ease((f - S_CTA - 4) / 6)
        if v > 0:
            bw = int(820 * v)
            d.rounded_rectangle((W / 2 - bw / 2, 1500, W / 2 + bw / 2, 1590), 45, fill=RED + (255,))
            if v > 0.9:
                d.text((W / 2, 1545), "MCB ko kabhi bypass mat karo!", font=font(MONT, 42), fill=WHT, anchor="mm")
    im.alpha_composite(lay)
    out = np.array(im.convert("RGB"))
    for s_ in (HOOK_TRIP, S_GUARD, S_OVER, OVER_TRIP, S_SHORT, SHORT_AT, S_FIX, S_CTA):
        a = f - s_
        if 0 <= a < 5:
            out = b.zoom(out, 1 + (0.08 if s_ in (HOOK_TRIP, OVER_TRIP, SHORT_AT) else 0.05) * (1 - a / 5) ** 2)
    b.rainbow_bar(out, int(W * (f + 1) / TOTAL))
    return out


# ------------------------------------------------------------------ audio
def beep(freq, dur, vol=0.5):
    n = int(dur * SR)
    tt = np.arange(n) / SR
    return np.sin(2 * np.pi * freq * tt) * np.minimum(1, tt / 0.004) * np.minimum(1, (dur - tt) / 0.02) * vol


def clack():
    return b.detent_click() * 1.6


def build_audio():
    os.makedirs(WORK, exist_ok=True)
    total = TOTAL / FPS
    fx.write_wav(os.path.join(WORK, "music.wav"), j2d.pad(total + 0.05))
    buf = np.zeros(int((total + 0.05) * SR))
    P = fx.place
    P(buf, fx.boom()[: int(0.6 * SR)], 0.0, 0.45)
    P(buf, clack(), t(HOOK_TRIP), 1.0)
    P(buf, fx.boom()[: int(0.4 * SR)], t(HOOK_TRIP), 0.5)
    for s_ in (S_GUARD, S_OVER, S_SHORT, S_FIX, S_CTA):
        P(buf, fx.whoosh(0.25, s_) * 0.6, max(0, t(s_) - 0.12), 0.35)
    for o in app_on():                                                  # switches clicking on
        P(buf, b.detent_click(), t(S_OVER + o), 0.7)
    n = int(t(OVER_TRIP - S_OVER - app_on()[3]) * SR)                   # rising hum as the load grows
    tt = np.arange(n) / SR
    hum = np.sin(2 * np.pi * (100 + 60 * tt / tt[-1]) * tt) * np.minimum(1, tt / 0.2) * 0.25
    P(buf, hum, t(S_OVER + app_on()[3]), 0.5)
    P(buf, clack(), t(OVER_TRIP), 1.0)
    P(buf, fx.boom()[: int(0.4 * SR)], t(OVER_TRIP), 0.5)
    m = int(0.5 * SR)
    crackle = fx.filt(fx.noise(m, 11), "highpass", 1500) * (np.random.default_rng(2).random(m) > 0.6) * np.exp(-np.arange(m) / SR * 5)
    P(buf, crackle * 1.3, t(SHORT_AT), 0.9)
    P(buf, fx.boom()[: int(0.5 * SR)], t(SHORT_AT), 0.6)
    P(buf, clack(), t(SHORT_AT + SHORT_TRIP), 1.0)
    for k in range(3):
        P(buf, beep(880 if k % 2 == 0 else 660, 0.18, 0.4), t(S_FIX) + k * 0.22, 0.4)
    P(buf, b.ok_beep(), t(S_FIX + 20), 0.45)
    P(buf, b.fanfare8()[: int(0.9 * SR)] * 0.5, t(S_CTA), 0.4)
    P(buf, fx.whoosh(0.4, 5) * 0.6, t(CLIP) - 0.2, 0.45)
    for a_ in b31.BTN_POP:
        P(buf, fx.pop(), t(CLIP + a_), 0.35)
    for a_ in b31.BTN_PRESS:
        P(buf, b.ok_beep()[: int(0.09 * SR)] * 0.6, t(CLIP + a_), 0.4)
    P(buf, fx.ding(), t(CLIP + b31.BTN_PRESS[2] + 1), 0.5)
    fx.write_wav(os.path.join(WORK, "sfx.wav"), buf)
    fc = ("[0:a]loudnorm=I=-20:TP=-3,aformat=sample_rates=48000:channel_layouts=stereo[m];"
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
            fr = b31.outro(f - CLIP, last, "Naya fact pata chala?", badge=badge, dim=0.55, sub_big=True)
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
