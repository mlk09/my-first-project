#!/usr/bin/env python3
"""Bijli Ka Gyaan #2 - 'Plug me 3 pin kyun hote hain? Teesra pin sabse MOTA kyun?' (20 s 2D neon explainer).
Indian 3-pin plug (IS 1293): top EARTH pin is the longest and thickest; bottom LIVE and NEUTRAL. Scenes: hook with a
big glowing plug -> pin labels (Live = bijli aati, Neutral = wapas jaati, Earth = suraksha) -> side view: plug goes
into the socket and the earth pin touches first / leaves last -> fault: live wire touches the metal body of a
washing machine, with earth the fault current runs to the ground and the MCB trips (person safe) -> without earth
the body stays live (danger) -> CTA, then the Like / Share / big SUBSCRIBE page.
Usage: python3 edit43/build.py [preview FRAMES OUT]"""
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


b31 = _load("b31", os.path.join(ROOT, "edit31", "build.py"))
j2d = _load("j2d", os.path.join(ROOT, "edit38", "jarvis2d.py"))
b = b31.b
fx, e5, font, txt, pop_s, ease, head = b.fx, b.e5, b.font, b.txt, b.pop_s, b.ease, b.head
MONT, BOLD, INK, WHT, YEL, CYAN, GRN = b.MONT, b.BOLD, b.INK, b.WHT, b.YEL, b.CYAN, b.GRN
RED, ORG, BLU, PURP = (255, 70, 70), (255, 150, 40), (70, 140, 255), (130, 60, 255)
W, H, FPS, SR = 1080, 1920, 24, 48000
WORK = os.path.join(HERE, "work")
OUT = os.path.join(HERE, "output", "plug-3-pin-why-earth-pin-SHORT.mp4")
S_PINS, S_IN, S_FAULT, S_NOEARTH, S_CTA = 48, 120, 200, 300, 360
TRIP_AT = S_FAULT + 50
LAB_N, LAB_E = 20, 40                    # pin labels appear (frames after S_PINS)
IN_DELAY, IN_FR, PULL_AT = 0, 44, 52     # plug insertion timing (frames after S_IN)
CLIP, OUTRO = 408, 72
TOTAL = CLIP + OUTRO


def t(f):
    return f / FPS


# ------------------------------------------------------------------ helpers
def chip(d, x, y, text, col, size=42):
    tw = d.textlength(text, font=font(MONT, size)) + 44
    x = min(max(x, tw / 2 + 20), W - tw / 2 - 20)
    d.rounded_rectangle((x - tw / 2, y - size * 0.8, x + tw / 2, y + size * 0.8), int(size * 0.75), fill=(10, 14, 24, 235), outline=col + (255,), width=5)
    d.text((x, y), text, font=font(MONT, size), fill=col, anchor="mm")


def glow(lay, box, col, r, ell=True):
    g = Image.new("RGBA", lay.size)
    gd = ImageDraw.Draw(g)
    (gd.ellipse if ell else gd.rounded_rectangle)(box, fill=col + (200,))
    lay.alpha_composite(g.filter(ImageFilter.GaussianBlur(r)))


def badge(lay, d):
    d.rounded_rectangle((W - 400, 34, W - 30, 104), 35, fill=(255, 255, 255, 235))
    d.text((W - 190, 69), "The IOT Engineer", font=font(MONT, 30), fill=INK, anchor="mm")
    lay.alpha_composite(e5.emoji("⚡", 46), (W - 388, 46))


# ------------------------------------------------------------------ plug, front view (Indian 3-pin)
PIN_COL = {"E": GRN, "L": RED, "N": BLU}


def plug_front(lay, cx, cy, s, f, hi=None):
    d = ImageDraw.Draw(lay)
    glow(lay, (cx - 330 * s, cy - 330 * s, cx + 330 * s, cy + 330 * s), (60, 160, 255), 60 * s)
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle((cx - 270 * s, cy - 250 * s, cx + 270 * s, cy + 250 * s), int(80 * s), fill=(28, 30, 38, 255), outline=(120, 125, 140, 255), width=int(8 * s))
    d.rounded_rectangle((cx - 230 * s, cy - 210 * s, cx + 230 * s, cy + 210 * s), int(60 * s), fill=(40, 42, 52, 255))
    pins = {"E": (cx, cy - 95 * s, 46 * s), "L": (cx - 120 * s, cy + 110 * s, 30 * s), "N": (cx + 120 * s, cy + 110 * s, 30 * s)}
    for k, (px, py, r) in pins.items():
        if hi and k in hi:
            glow(lay, (px - r * 2.2, py - r * 2.2, px + r * 2.2, py + r * 2.2), PIN_COL[k], 18 * s)
        d = ImageDraw.Draw(lay)
        d.ellipse((px - r, py - r, px + r, py + r), fill=(205, 175, 80, 255), outline=(255, 230, 140, 255), width=int(5 * s))
        d.ellipse((px - r * 0.45, py - r * 0.55, px - r * 0.05, py - r * 0.15), fill=(255, 245, 200, 220))
    return pins


# ------------------------------------------------------------------ side view: plug into socket
def side_insert(lay, f):
    a = f - S_IN
    u = ease((a - IN_DELAY) / IN_FR) - 0.6 * ease((a - PULL_AT) / 20)     # goes in, then pulled half out
    sx = 760                                                            # socket face
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle((sx, 700, sx + 260, 1220), 30, fill=(230, 232, 238, 255), outline=(150, 155, 170, 255), width=6)
    for y, col in ((800, GRN), (1000, RED), (1100, BLU)):
        d.rectangle((sx, y - 22, sx + 110, y + 22), fill=(40, 42, 52, 255))
    body_x = 140 + 330 * u                                              # plug body right edge = body_x + 300
    d.rounded_rectangle((body_x, 720, body_x + 300, 1200), 50, fill=(28, 30, 38, 255), outline=(120, 125, 140, 255), width=6)
    d.rectangle((body_x - 160, 930, body_x, 990), fill=(20, 20, 24, 255))                 # cable
    pins = [("E", 800, 300, 28), ("L", 1000, 140, 15), ("N", 1100, 140, 15)]           # earth longest + thickest
    touch = {}
    for k, y, L, th in pins:
        x0 = body_x + 300
        x1 = x0 + L
        on = x1 >= sx
        touch[k] = on
        if on:
            glow(lay, (x0, y - th * 2.2, x1, y + th * 2.2), PIN_COL[k], 14, ell=False)
        d = ImageDraw.Draw(lay)
        d.rounded_rectangle((x0, y - th, x1, y + th), int(th * 0.8), fill=(205, 175, 80, 255), outline=(255, 230, 140, 255), width=4)
        d.text((x0 + 30, y - th - 34), {"E": "EARTH", "L": "LIVE", "N": "NEUTRAL"}[k], font=font(MONT, 34), fill=PIN_COL[k], anchor="lm")
    return touch, u


# ------------------------------------------------------------------ fault scene
def washing_machine(lay, x, y, live):
    d = ImageDraw.Draw(lay)
    if live:
        glow(lay, (x - 30, y - 30, x + 330, y + 410), (255, 60, 60), 30, ell=False)
        d = ImageDraw.Draw(lay)
    d.rounded_rectangle((x, y, x + 300, y + 380), 26, fill=(200, 205, 215, 255), outline=(120, 125, 140, 255), width=6)
    d.rectangle((x + 20, y + 20, x + 280, y + 70), fill=(150, 155, 170, 255))
    d.ellipse((x + 60, y + 120, x + 240, y + 300), fill=(60, 120, 170, 255), outline=(90, 95, 110, 255), width=10)
    d.text((x + 150, y + 345), "METAL BODY", font=font(MONT, 26), fill=INK, anchor="mm")


def ground(d, x, y):
    for k, w in enumerate((90, 60, 30)):
        d.line((x - w / 2, y + k * 16, x + w / 2, y + k * 16), fill=GRN + (255,), width=7)


def flow_arrows(lay, pts, col, f, n=6):
    d = ImageDraw.Draw(lay)
    d.line(pts, fill=col + (140,), width=10)
    segs = [(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    lens = [math.dist(a_, b_) for a_, b_ in segs]
    total = sum(lens)
    for k in range(n):
        u = ((f * 0.03 + k / n) % 1) * total
        for (p0, p1), L in zip(segs, lens):
            if u <= L:
                x = p0[0] + (p1[0] - p0[0]) * u / L
                y = p0[1] + (p1[1] - p0[1]) * u / L
                d.ellipse((x - 13, y - 13, x + 13, y + 13), fill=col + (255,))
                break
            u -= L


def fault_scene(lay, f, earthed):
    d = ImageDraw.Draw(lay)
    mx, my = 380, 760
    washing_machine(lay, mx, my, live=(not earthed) or f < TRIP_AT)
    d = ImageDraw.Draw(lay)
    # live wire in from the left, spark where it touches the body
    d.line((60, 860, mx, 860), fill=RED + (255,), width=10)
    if earthed and f >= TRIP_AT:
        d.line((60, 860, 160, 860), fill=(80, 80, 90, 255), width=10)
    else:
        rng = np.random.default_rng(f)
        for k in range(6):
            a = rng.uniform(0, 2 * math.pi)
            r = rng.uniform(20, 60)
            d.line((mx, 860, mx + r * math.cos(a), 860 + r * math.sin(a)), fill=(255, 240, 150, 255), width=5)
    gx, gy = mx + 150, 1330
    person = e5.emoji("🧍", 260)
    px = mx + 360
    if earthed:
        if f < TRIP_AT:
            flow_arrows(lay, [(mx + 150, my + 380), (gx, gy)], GRN, f)
        d = ImageDraw.Draw(lay)
        ground(d, gx, gy)
        d.text((gx, gy + 70), "EARTH", font=font(MONT, 36), fill=GRN, anchor="mm")
        # MCB
        on = f >= TRIP_AT
        d.rounded_rectangle((70, 980, 250, 1160), 20, fill=(240, 240, 245, 255), outline=(120, 125, 140, 255), width=5)
        d.text((160, 1020), "MCB", font=font(MONT, 34), fill=INK, anchor="mm")
        d.rounded_rectangle((130, 1050, 190, 1140), 10, fill=(RED if not on else (60, 200, 90)) + (255,))
        d.text((160, 1190), "TRIP!" if on else "ON", font=font(MONT, 38), fill=(GRN if on else WHT), anchor="mm")
        lay.alpha_composite(person, (int(px), 900))
        if on:
            lay.alpha_composite(e5.emoji("✅", 90), (int(px + 150), 860))
    else:
        flow_arrows(lay, [(mx + 300, 960), (px + 90, 1000), (px + 130, 1160), (px + 130, gy)], RED, f)
        d = ImageDraw.Draw(lay)
        ground(d, px + 130, gy)
        lay.alpha_composite(person, (int(px), 900))
        if (f // 4) % 2 == 0:
            lay.alpha_composite(e5.emoji("⚠️", 100), (int(px + 140), 840))


# ------------------------------------------------------------------ frame
def frame(f):
    im = Image.fromarray(np.clip(j2d.background(0), 0, 255).astype(np.uint8)).convert("RGBA")
    if f >= S_NOEARTH and f < S_CTA and (f // 4) % 2 == 0:
        im.alpha_composite(Image.new("RGBA", (W, H), (255, 0, 30, 35)))
    lay = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(lay)
    if f < S_PINS:
        plug_front(lay, W / 2, 980, 1.35 + 0.03 * math.sin(f * 0.3), f, hi=("E",) if (f // 8) % 2 == 0 else ())
        d = ImageDraw.Draw(lay)
        chip(d, W / 2, 620, "Ye wala sabse MOTA kyun?", YEL)
        d.line((W / 2, 660, W / 2, 790), fill=YEL + (255,), width=6)
    elif f < S_IN:
        a = f - S_PINS
        pins = plug_front(lay, W / 2, 930, 1.15, f, hi=tuple(k for k, at in (("L", 0), ("N", LAB_N), ("E", LAB_E)) if a >= at))
        d = ImageDraw.Draw(lay)
        lab = [("L", "LIVE = Bijli aati", 300, 1500, 0), ("N", "NEUTRAL = Wapas jaati", 760, 1640, LAB_N),
               ("E", "EARTH = Suraksha guard", W / 2, 570, LAB_E)]
        for k, text, x, y, at in lab:
            if a >= at:
                px, py, _ = pins[k]
                ty = y - 40 if y > py else y + 40
                d.line((px, py, x, ty), fill=PIN_COL[k] + (255,), width=5)
        for k, text, x, y, at in lab:
            if a >= at:
                chip(d, x, y, text, PIN_COL[k], 44)
    elif f < S_FAULT:
        touch, u = side_insert(lay, f)
        d = ImageDraw.Draw(lay)
        a = f - S_IN
        if a < PULL_AT:
            if touch["E"] and not touch["L"]:
                chip(d, W / 2, 1380, "EARTH sabse pehle judta!", GRN, 46)
            elif touch["L"]:
                chip(d, W / 2, 1380, "Phir LIVE aur NEUTRAL", WHT, 46)
        elif not touch["L"]:
            chip(d, W / 2, 1380, "Nikalte waqt EARTH sabse BAAD me", GRN, 42)
        d.text((W / 2, 1490), "Lamba + mota = sabse pehle, sabse aakhir tak", font=font(BOLD, 38), fill=(210, 220, 240), anchor="mm")
    elif f < S_NOEARTH:
        fault_scene(lay, f, earthed=True)
    elif f < S_CTA:
        fault_scene(lay, f, earthed=False)
    else:
        plug_front(lay, W / 2, 980, 1.2, f, hi=("E", "L", "N"))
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
    if f < S_PINS:
        head(lay, d, "Plug me 3 pin kyun hote hain?", 185, 70, YEL, "🔌", 1 + 0.03 * math.sin(f * 0.6))
        head(lay, d, "Bijli Ka Gyaan #2", 290, 56, CYAN, "⚡", pop_s(f - 8, 5))
    elif f < S_IN:
        head(lay, d, "Teeno ka alag kaam", 200, 88, WHT, "👇", pop_s(f - S_PINS, 5))
    elif f < S_FAULT:
        head(lay, d, "Mota pin = EARTH", 200, 96, GRN, "💪", pop_s(f - S_IN, 5))
    elif f < S_NOEARTH:
        if f < TRIP_AT:
            head(lay, d, "Machine ki body me current!", 200, 70, RED, "😱", pop_s(f - S_FAULT, 5))
        else:
            head(lay, d, "Earth ne bacha liya!", 200, 86, GRN, "🛡️", pop_s(f - TRIP_AT, 5))
            d.text((W / 2, 300), "Current zameen me gaya → MCB TRIP", font=font(BOLD, 44), fill=(210, 220, 240), anchor="mm")
    elif f < S_CTA:
        head(lay, d, "Earth na ho to?", 200, 100, RED, "⚠️", pop_s(f - S_NOEARTH, 5))
        d.text((W / 2, 300), "Current aapke shareer se jaayega!", font=font(BOLD, 46), fill=(255, 200, 200), anchor="mm")
    else:
        head(lay, d, "Aapke ghar me 2 pin ya 3 pin?", 190, 66, YEL, "👇", pop_s(f - S_CTA, 5))
        v = ease((f - S_CTA - 4) / 6)
        if v > 0:
            bw = int(820 * v)
            d.rounded_rectangle((W / 2 - bw / 2, 1500, W / 2 + bw / 2, 1590), 45, fill=RED + (255,))
            if v > 0.9:
                d.text((W / 2, 1545), "Earth wala socket hi use karo!", font=font(MONT, 42), fill=WHT, anchor="mm")
    im.alpha_composite(lay)
    out = np.array(im.convert("RGB"))
    for s_ in (S_PINS, S_IN, S_FAULT, TRIP_AT, S_NOEARTH, S_CTA):
        a = f - s_
        if 0 <= a < 5:
            out = b.zoom(out, 1 + 0.05 * (1 - a / 5) ** 2)
    b.rainbow_bar(out, int(W * (f + 1) / TOTAL))
    return out


# ------------------------------------------------------------------ audio
def beep(freq, dur, vol=0.5):
    n = int(dur * SR)
    tt = np.arange(n) / SR
    return np.sin(2 * np.pi * freq * tt) * np.minimum(1, tt / 0.004) * np.minimum(1, (dur - tt) / 0.02) * vol


def build_audio():
    os.makedirs(WORK, exist_ok=True)
    total = TOTAL / FPS
    fx.write_wav(os.path.join(WORK, "music.wav"), j2d.pad(total + 0.05))
    buf = np.zeros(int((total + 0.05) * SR))
    P = fx.place
    P(buf, fx.boom()[: int(0.6 * SR)], 0.0, 0.45)
    for s_ in (S_PINS, S_IN, S_FAULT, S_NOEARTH, S_CTA):
        P(buf, fx.whoosh(0.25, s_) * 0.6, max(0, t(s_) - 0.12), 0.35)
    for k_ in (0, LAB_N, LAB_E):
        P(buf, fx.pop(), t(S_PINS + k_), 0.35)
    P(buf, b.detent_click(), t(S_IN + IN_DELAY + int(0.15 * IN_FR)), 0.9)   # earth pin touches
    P(buf, b.detent_click(), t(S_IN + IN_DELAY + int(0.53 * IN_FR)), 0.7)
    m = int(1.6 * SR)
    u = np.arange(m) / SR
    buzz = fx.filt(fx.noise(m, 13), "highpass", 1500) * (np.random.default_rng(3).random(m) > 0.7) * 0.8
    P(buf, buzz, t(S_FAULT + 4), 0.5)
    P(buf, b.detent_click() * 1.5, t(TRIP_AT), 1.0)                   # MCB clack
    P(buf, fx.boom()[: int(0.3 * SR)], t(TRIP_AT), 0.4)
    P(buf, b.ok_beep(), t(TRIP_AT) + 0.15, 0.4)
    for k in range(5):
        P(buf, beep(880 if k % 2 == 0 else 660, 0.18, 0.4), t(S_NOEARTH) + k * 0.22, 0.45)
    P(buf, buzz, t(S_NOEARTH + 4), 0.5)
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
