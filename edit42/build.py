#!/usr/bin/env python3
"""'Bird ko bijli ke taar pe current kyun nahi lagta?' - 20 s 2D neon explainer short. Night city, utility poles,
two high-voltage wires with flowing electrons; a bird sits on one wire. Explains: current needs a PATH between two
different voltages - both feet on the same wire = 0 V difference (voltmeter between the feet reads 0 V), so the
current stays in the wire ('highway vs gali'); if the bird touches a second wire there is a path -> ZAP (cartoon,
the bird flies off). Safety card for humans, CTA, then the Like / Share / big SUBSCRIBE page.
Usage: python3 edit42/build.py [preview FRAMES OUT]"""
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
RED, ORG = (255, 70, 70), (255, 150, 40)
W, H, FPS, SR = 1080, 1920, 24, 48000
WORK = os.path.join(HERE, "work")
OUT = os.path.join(HERE, "output", "bird-on-wire-why-no-shock-SHORT.mp4")
S_PATH, S_ZERO, S_ROAD, S_ZAP, S_SAFE, S_CTA = 48, 110, 180, 240, 320, 372
ZAP_AT = S_ZAP + 34
CLIP, OUTRO = 408, 72
TOTAL = CLIP + OUTRO                     # 480 = 20 s
WIRE1, WIRE2 = 940, 1240                 # wire heights at the middle
BIRD_X = 520


def t(f):
    return f / FPS


def wire_y(x, base, sag=70):
    u = (x - W / 2) / (W / 2)
    return base - sag * (1 - u * u)


# ------------------------------------------------------------------ background
_BG = None


def background():
    global _BG
    if _BG is None:
        yy = np.arange(H, dtype=np.float32)[:, None]
        sky = np.zeros((H, W, 3), np.float32)
        sky[..., 0] = 8 + 22 * (yy / H)
        sky[..., 1] = 10 + 18 * (yy / H)
        sky[..., 2] = 30 + 40 * (yy / H)
        im = Image.fromarray(sky.astype(np.uint8)).convert("RGBA")
        d = ImageDraw.Draw(im)
        rng = np.random.default_rng(4)
        for _ in range(90):                                         # stars
            x, y, r = rng.uniform(0, W), rng.uniform(0, 700), rng.uniform(1, 2.6)
            d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 230, int(rng.uniform(120, 255))))
        d.ellipse((800, 420, 920, 540), fill=(250, 245, 220, 255))   # moon
        x = 0                                                       # city skyline
        while x < W:
            bw, bh = rng.uniform(70, 150), rng.uniform(220, 560)
            d.rectangle((x, H - bh - 260, x + bw, H), fill=(14, 18, 34, 255))
            for wy in range(int(H - bh - 230), H - 300, 46):
                for wx in range(int(x + 14), int(x + bw - 20), 34):
                    if rng.random() < 0.35:
                        d.rectangle((wx, wy, wx + 14, wy + 20), fill=(255, 210, 120, 200))
            x += bw + rng.uniform(4, 16)
        d.rectangle((0, H - 270, W, H), fill=(10, 12, 22, 255))
        for px in (40, W - 40):                                     # poles + cross arms
            d.rectangle((px - 18, 640, px + 18, H - 260), fill=(70, 50, 36, 255))
            d.rectangle((px - 90, 870, px + 90, 894), fill=(80, 58, 40, 255))
            d.rectangle((px - 90, 1170, px + 90, 1194), fill=(80, 58, 40, 255))
        _BG = im
    return _BG.copy()


def draw_wires(lay, f, live2=True, glow1=1.0):
    d = ImageDraw.Draw(lay)
    g = Image.new("RGBA", lay.size)
    gd = ImageDraw.Draw(g)
    for base, col in ((WIRE1 - 150, (255, 210, 60)), (WIRE2 - 150, (80, 200, 255))):
        pts = [(x, wire_y(x, base + 150)) for x in range(-20, W + 21, 20)]
        gd.line(pts, fill=col + (160,), width=18)
        d.line(pts, fill=(30, 30, 34, 255), width=9)
        d.line(pts, fill=col + (255,), width=3)
    lay.alpha_composite(g.filter(ImageFilter.GaussianBlur(10)))
    # electrons flowing along both wires
    d = ImageDraw.Draw(lay)
    for base, col, sp in ((WIRE1, (255, 235, 120), 1.0), (WIRE2, (140, 225, 255), -0.8)):
        for k in range(26):
            x = ((k * 46 + f * 14 * sp) % (W + 80)) - 40
            y = wire_y(x, base)
            d.ellipse((x - 7, y - 7, x + 7, y + 7), fill=col + (255,))


def chip(d, x, y, text, col):
    tw = d.textlength(text, font=font(MONT, 44)) + 44
    x = min(max(x, tw / 2 + 20), W - tw / 2 - 20)
    d.rounded_rectangle((x - tw / 2, y - 34, x + tw / 2, y + 34), 32, fill=(10, 14, 24, 235), outline=col + (255,), width=5)
    d.text((x, y), text, font=font(MONT, 44), fill=col, anchor="mm")


def draw_bird(lay, f, x, base, scale=1.75, shocked=0.0, fly=0.0):
    s = int(230 * scale)
    bird = e5.emoji("🐦", s)
    y = wire_y(x, base) - s * 0.86
    if fly > 0:                                                    # flies off up-right after the zap
        x += 520 * fly
        y -= 700 * fly * fly
        bird = bird.rotate(15 * math.sin(f * 1.2), expand=True, resample=Image.BICUBIC)
    if shocked > 0:
        jx = 10 * math.sin(f * 3.1) * shocked
        bird = bird.rotate(8 * math.sin(f * 2.3) * shocked, expand=True, resample=Image.BICUBIC)
        x += jx
    lay.alpha_composite(bird, (int(x - bird.width / 2), int(y)))
    return x, y


def zap(lay, f, x0, y0, x1, y1, amt):
    if amt <= 0:
        return
    rng = np.random.default_rng(f)
    g = Image.new("RGBA", lay.size)
    gd = ImageDraw.Draw(g)
    for k in range(3):
        pts = []
        for i in range(9):
            u = i / 8
            pts.append((x0 + (x1 - x0) * u + rng.uniform(-28, 28) * (0 < i < 8), y0 + (y1 - y0) * u))
        gd.line(pts, fill=(255, 255, 200, 255), width=10 - 2 * k)
    lay.alpha_composite(g.filter(ImageFilter.GaussianBlur(10)))
    lay.alpha_composite(g)


def voltmeter(lay, x, y, u):
    if u <= 0.05:
        return
    d = ImageDraw.Draw(lay)
    w_, h_ = 300 * u, 190 * u
    d.rounded_rectangle((x - w_ / 2, y, x + w_ / 2, y + h_), 24, fill=(250, 200, 40, 255), outline=WHT + (255,), width=5)
    if u > 0.9:
        d.rounded_rectangle((x - 120, y + 20, x + 120, y + 110), 12, fill=(30, 40, 30, 255))
        d.text((x, y + 65), "0.0 V", font=font(MONT, 64), fill=(120, 255, 140), anchor="mm")
        d.text((x, y + 150), "VOLTMETER", font=font(MONT, 28), fill=INK, anchor="mm")


def bubble(lay, text, y, col, u, em=None):
    if u <= 0.05:
        return
    d = ImageDraw.Draw(lay)
    fs = 50
    while d.textlength(text, font=font(MONT, fs)) > 860 and fs > 32:
        fs -= 2
    fnt = font(MONT, fs)
    tw = d.textlength(text, font=fnt) + 80 + (70 if em else 0)
    x0 = W / 2 - tw / 2 * u
    d.rounded_rectangle((x0, y, W - x0, y + 104), 50, fill=(10, 14, 24, 240), outline=col + (255,), width=6)
    if u > 0.9:
        tx = W / 2 - (tw - 80) / 2
        d.text((tx, y + 52), text, font=fnt, fill=WHT, anchor="lm")
        if em:
            lay.alpha_composite(e5.emoji(em, 58), (int(tx + d.textlength(text, font=fnt) + 12), int(y + 23)))


def badge(lay, d):
    d.rounded_rectangle((W - 400, 34, W - 30, 104), 35, fill=(255, 255, 255, 235))
    d.text((W - 190, 69), "The IOT Engineer", font=font(MONT, 30), fill=INK, anchor="mm")
    lay.alpha_composite(e5.emoji("⚡", 46), (W - 388, 46))


def frame(f):
    im = background()
    lay = Image.new("RGBA", (W, H))
    draw_wires(lay, f)
    d = ImageDraw.Draw(lay)
    zap_amt = 1.0 if ZAP_AT <= f < ZAP_AT + 14 else 0.0
    fly = ease((f - ZAP_AT - 14) / 30) if f >= ZAP_AT + 14 and f < S_SAFE else 0.0
    if f < S_ZAP:
        bx, by = draw_bird(lay, f, BIRD_X, WIRE1)
    elif f < S_SAFE:
        # the bird stretches a wing down towards the lower wire
        drop = ease((f - S_ZAP - 6) / 24)
        bx, by = draw_bird(lay, f, BIRD_X, WIRE1, shocked=zap_amt, fly=fly)
        if fly == 0:
            y1 = wire_y(BIRD_X + 90, WIRE1) - 120
            y2 = y1 + (wire_y(BIRD_X + 130, WIRE2) - y1) * drop
            dd = ImageDraw.Draw(lay)                                  # wing stretching down to the lower wire
            dd.polygon([(BIRD_X + 40, y1 - 40), (BIRD_X + 110, y1 + 10), (BIRD_X + 150, y2), (BIRD_X + 100, y2 - 30)], fill=(70, 150, 230, 255))
            dd.line([(BIRD_X + 40, y1 - 40), (BIRD_X + 150, y2)], fill=(40, 100, 180, 255), width=5)
            if drop > 0.95:
                zap(lay, f, BIRD_X + 150, y2, BIRD_X + 60, wire_y(BIRD_X + 60, WIRE1), zap_amt)
    else:
        bx, by = draw_bird(lay, f, BIRD_X, WIRE1)
    d = ImageDraw.Draw(lay)
    if f < S_ZERO:
        chip(d, 860, wire_y(860, WIRE1) - 80, "11,000 V", YEL)
    if S_ZERO <= f < S_ROAD:
        a = f - S_ZERO
        xl, xr = BIRD_X - 60, BIRD_X + 60
        yl = wire_y(xl, WIRE1)
        d.line((xl, yl + 6, xl - 40, yl + 150), fill=(255, 80, 80, 255), width=8)
        d.line((xr, yl + 6, xr + 40, yl + 150), fill=(60, 60, 70, 255), width=8)
        voltmeter(lay, BIRD_X, yl + 140, pop_s(a - 4, 6))
        d = ImageDraw.Draw(lay)
        chip(d, BIRD_X - 200, yl - 470, "Pair 1: 11,000 V", YEL)
        chip(d, BIRD_X + 220, yl - 390, "Pair 2: 11,000 V", YEL)
    if S_ROAD <= f < S_ZAP:                                         # highway vs gali
        a = f - S_ROAD
        y = wire_y(BIRD_X, WIRE1)
        g = Image.new("RGBA", lay.size)
        gd = ImageDraw.Draw(g)
        pts = [(x, wire_y(x, WIRE1)) for x in range(60, W - 59, 20)]
        gd.line(pts, fill=(255, 230, 80, 200), width=34)
        lay.alpha_composite(g.filter(ImageFilter.GaussianBlur(12)))
        d = ImageDraw.Draw(lay)
        if a > 10:
            d.arc((BIRD_X - 110, y - 330, BIRD_X + 110, y + 20), 180, 360, fill=(255, 255, 255, 220), width=7)
            d.line((BIRD_X - 60, y - 330, BIRD_X + 60, y - 210), fill=RED + (255,), width=14)
            d.line((BIRD_X + 60, y - 330, BIRD_X - 60, y - 210), fill=RED + (255,), width=14)
        chip(d, 760, y + 130, "Taar = HIGHWAY", GRN)
        chip(d, BIRD_X, y - 470, "Chidiya = patli gali", RED)
    if S_ZAP <= f < S_SAFE and f >= ZAP_AT:
        chip(d, 700, wire_y(700, WIRE2) + 100, "Dusra taar = alag Volt", CYAN)
    if S_SAFE <= f < S_CTA:                                         # safety card
        u = pop_s(f - S_SAFE, 6)
        if u > 0.05:
            w_, h_ = 900 * u, 470 * u
            cy = 1470
            d.rounded_rectangle((W / 2 - w_ / 2, cy - h_ / 2, W / 2 + w_ / 2, cy + h_ / 2), 40, fill=(40, 10, 14, 245), outline=RED + (255,), width=8)
            if u > 0.9:
                lay.alpha_composite(e5.emoji("⚠️", 110), (int(W / 2 - 55), int(cy - 220)))
                d.text((W / 2, cy - 40), "Insaan zameen pe khada hai", font=font(MONT, 48), fill=WHT, anchor="mm")
                d.text((W / 2, cy + 30), "= current ko raasta mil jaata hai!", font=font(MONT, 42), fill=(255, 200, 200), anchor="mm")
                d.rounded_rectangle((W / 2 - 360, cy + 90, W / 2 + 360, cy + 180), 40, fill=RED + (255,))
                d.text((W / 2, cy + 135), "Bijli ke taar KABHI mat chhuna", font=font(MONT, 40), fill=WHT, anchor="mm")
    im.alpha_composite(lay)
    if zap_amt:                                                     # white flash on the zap
        k = 1 - (f - ZAP_AT) / 14
        im.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 230, int(170 * k * (0.6 + 0.4 * ((f // 2) % 2))))))
    # top shade + captions
    sh = Image.new("L", (1, H))
    sh.putdata([int(190 * max(0, 1 - y_ / 400)) for y_ in range(H)])
    top = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    top.putalpha(sh.resize((W, H)))
    im.alpha_composite(top)
    lay = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(lay)
    badge(lay, d)
    d = ImageDraw.Draw(lay)
    if f < S_PATH:
        head(lay, d, "Chidiya ko current kyun nahi lagta?", 185, 64, YEL, "🐦", 1 + 0.03 * math.sin(f * 0.6))
        head(lay, d, "11,000 Volt ke taar pe bhi!", 290, 64, ORG, "😱", pop_s(f - 8, 5))
    elif f < S_ZERO:
        head(lay, d, "Current ko RAASTA chahiye", 200, 74, CYAN, "🛣️", pop_s(f - S_PATH, 5))
        d.text((W / 2, 300), "Ek Volt se doosre Volt tak", font=font(BOLD, 46), fill=(210, 220, 240), anchor="mm")
    elif f < S_ROAD:
        head(lay, d, "Dono pair = Same Volt", 200, 82, YEL, "🦶", pop_s(f - S_ZERO, 5))
        d.text((W / 2, 300), "Farak = 0 Volt  →  Current = 0", font=font(BOLD, 46), fill=(210, 220, 240), anchor="mm")
    elif f < S_ZAP:
        head(lay, d, "Current aasaan raasta leta hai", 200, 68, GRN, "🏎️", pop_s(f - S_ROAD, 5))
        d.text((W / 2, 300), "Taar ka resistance chidiya se bahut kam", font=font(BOLD, 42), fill=(210, 220, 240), anchor="mm")
    elif f < S_SAFE:
        if f < ZAP_AT:
            head(lay, d, "Par agar dusra taar chhua...", 200, 72, WHT, "😬", pop_s(f - S_ZAP, 5))
        else:
            head(lay, d, "ZAP! Raasta ban gaya", 200, 88, RED, "⚡", pop_s(f - ZAP_AT, 4))
    elif f < S_CTA:
        head(lay, d, "Insaan ke liye?", 200, 96, RED, "⚠️", pop_s(f - S_SAFE, 5))
    else:
        head(lay, d, "Pata tha? Comment karo", 190, 74, YEL, "👇", pop_s(f - S_CTA, 5))
        bubble(lay, "YES ya NO?", 270, CYAN, pop_s(f - S_CTA - 6, 5), "🤔")
    im.alpha_composite(lay)
    out = np.array(im.convert("RGB"))
    for s_ in (S_PATH, S_ZERO, S_ROAD, S_ZAP, ZAP_AT, S_SAFE, S_CTA):
        a = f - s_
        if 0 <= a < 5:
            out = b.zoom(out, 1 + (0.09 if s_ == ZAP_AT else 0.05) * (1 - a / 5) ** 2)
    if zap_amt:
        out = b.zoom(out, 1.0, dx=12 * math.sin(f * 5))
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
    n = len(buf)
    tt = np.arange(n) / SR
    hum = (np.sin(2 * np.pi * 50 * tt) + 0.4 * np.sin(2 * np.pi * 100 * tt)) * 0.06       # 50 Hz power-line hum
    hum[int(t(S_SAFE) * SR):] *= 0.3
    buf += hum
    P = fx.place
    P(buf, fx.boom()[: int(0.6 * SR)], 0.0, 0.45)
    P(buf, np.concatenate([beep(2600, 0.06, 0.3), beep(3100, 0.08, 0.3)]), 0.25, 0.4)       # tweet
    for s_ in (S_PATH, S_ZERO, S_ROAD, S_ZAP, S_SAFE, S_CTA):
        P(buf, fx.whoosh(0.25, s_) * 0.6, max(0, t(s_) - 0.12), 0.35)
    P(buf, b.ok_beep(), t(S_ZERO + 10), 0.4)                                                 # voltmeter beep
    m = int(0.6 * SR)
    u = np.arange(m) / SR
    crackle = fx.filt(fx.noise(m, 11), "highpass", 1500) * (np.random.default_rng(2).random(m) > 0.6) * np.exp(-u * 4)
    P(buf, crackle * 1.2, t(ZAP_AT), 0.8)
    P(buf, fx.boom()[: int(0.5 * SR)], t(ZAP_AT), 0.6)
    for k in range(4):
        P(buf, np.concatenate([beep(2400 + 300 * k, 0.05, 0.3), beep(2900 + 300 * k, 0.06, 0.3)]), t(ZAP_AT + 16) + k * 0.18, 0.35)
    for k in range(3):
        P(buf, beep(880 if k % 2 == 0 else 660, 0.18, 0.4), t(S_SAFE) + k * 0.22, 0.4)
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
        ims = [Image.fromarray(frame(f)).resize((360, 640)) for f in fs]
        c = Image.new("RGB", (360 * len(ims), 640))
        for k_, im_ in enumerate(ims):
            c.paste(im_, (k_ * 360, 0))
        c.save(sys.argv[3])
    else:
        build_audio()
        build_video()
