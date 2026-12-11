#!/usr/bin/env python3
"""Second thumbnail pair for the voice version of Bijli Ka Gyaan #5: 'Plug laga = PAISA gaya!', money-wings sticker
'Rs 120 / mahina' (set-top box + router: 15 unit x Rs 8) and the Set-top Box + Wi-Fi Router cards on a cinematic blue background. 1080x1920 + 1280x720."""
import importlib.util
import os

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("t46", os.path.join(HERE, "make_thumbnail.py"))
t = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(t)                     # also rewrites thumbnail.jpg / _16x9 (deterministic)
m = t.m
YEL, WHT, INK, RED, GRN, PURP, ORG, CYAN = m.YEL, m.WHT, m.INK, m.RED, m.GRN, m.PURP, m.ORG, m.CYAN


def money(d, c, x, y, s=1.0):
    m.sticker(d, (x, y, x + 680 * s, y + 150 * s), GRN, r=int(60 * s), sh=int(14 * s), w=8)
    c.alpha_composite(m.e5.emoji("💸", int(120 * s)), (int(x + 20 * s), int(y + 15 * s)))
    d = ImageDraw.Draw(c)
    m.stext(d, (x + 410 * s, y + 75 * s), "Rs 120/mahina", 58 * s, WHT, stroke=6)


c = m.cine.frame_bg(70, "tv")
d = ImageDraw.Draw(c)
m.sticker(d, (290, 200, 790, 280), PURP, r=40, sh=10, w=6)
m.stext(d, (540, 240), "Bijli Ka Gyaan #5", 44, WHT, stroke=0)
m.emoji_txt(c, d, 540, 380, "Plug laga =", 96, YEL, "🔌")
m.stext(d, (540, 510), "PAISA GAYA!", 128, RED, stroke=12)
c.alpha_composite(t.card("📡", "Set-top Box", "9 UNIT", ORG, 6), (-10, 620))
c.alpha_composite(t.card("📶", "Wi-Fi Router", "6 UNIT", CYAN, -6), (550, 620))
d = ImageDraw.Draw(c)
money(d, c, 200, 1330)
d = ImageDraw.Draw(c)
m.stext(d, (540, 1580), "Sirf in 2 ka!", 60, YEL)
m.sticker(d, (60, 1630, 470, 1690), WHT, r=30, sh=8, w=5)
m.stext(d, (265, 1660), "@The IOT Engineer", 28, INK, stroke=0)
c.convert("RGB").save(os.path.join(HERE, "thumbnail_voice.jpg"), quality=95)

full = m.cine.frame_bg(70, "tv")
c = full.resize((1280, int(1280 * 1920 / 1080))).crop((0, 380, 1280, 1100))
d = ImageDraw.Draw(c)
m.sticker(d, (30, 30, 410, 100), PURP, r=34, sh=8, w=5)
m.stext(d, (220, 65), "Bijli Ka Gyaan #5", 36, WHT, stroke=0)
m.stext(d, (40, 200), "Plug laga =", 70, YEL, anchor="lm")
m.stext(d, (40, 320), "PAISA GAYA!", 86, RED, stroke=10, anchor="lm")
money(d, c, 40, 450, 0.85)
c.alpha_composite(t.card("📡", "Set-top Box", "9 UNIT", ORG, 6).resize((300, 376)), (690, 170))
c.alpha_composite(t.card("📶", "Wi-Fi Router", "6 UNIT", CYAN, -6).resize((300, 376)), (960, 170))
c.convert("RGB").save(os.path.join(HERE, "thumbnail_voice_16x9.jpg"), quality=95)
print("wrote voice thumbnails")
