#!/usr/bin/env python3
"""Thumbnails for Bijli Ka Gyaan #4 (edit45), in the video's cream comic style: '1 UNIT bijli = ?', Geyser
'30 MIN' VS LED '4.5 DIN' sticker cards. 1080x1920 (words inside y 190..1690) + 1280x720."""
import importlib.util
import os

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("b45", os.path.join(HERE, "..", "build.py"))
m = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(m)
YEL, WHT, INK, RED, GRN, PURP = m.YEL, m.WHT, m.INK, m.RED, m.GRN, m.PURP


def card(em, name, val, col, ang):
    lay = Image.new("RGBA", (500, 640))
    d = ImageDraw.Draw(lay)
    m.sticker(d, (20, 20, 470, 600), WHT, r=40, sh=20, w=10)
    d.rounded_rectangle((30, 30, 460, 140), 32, fill=col + (255,))
    d.line((30, 140, 460, 140), fill=INK, width=10)
    m.stext(d, (245, 85), name, m.fit(d, name, 64, 380), WHT, stroke=6)
    lay.alpha_composite(m.e5.emoji(em, 250), (120, 170))
    d = ImageDraw.Draw(lay)
    m.sticker(d, (50, 450, 440, 570), YEL, r=40, sh=10, w=7)
    m.stext(d, (245, 510), val, m.fit(d, val, 80, 350), INK, stroke=0)
    return lay.rotate(ang, expand=True, resample=Image.BICUBIC)


def vs(d, x, y, s=1.0):
    d.ellipse((x - 85 * s + 10, y - 85 * s + 10, x + 85 * s + 10, y + 85 * s + 10), fill=INK)
    d.ellipse((x - 85 * s, y - 85 * s, x + 85 * s, y + 85 * s), fill=RED, outline=INK, width=8)
    m.stext(d, (x, y), "VS", 80 * s, WHT, stroke=0)


c = m.background(30).copy()
d = ImageDraw.Draw(c)
m.sticker(d, (W0 := 290, 200, 790, 280), PURP, r=40, sh=10, w=6)
m.stext(d, (540, 240), "Bijli Ka Gyaan #4", 44, WHT, stroke=0)
m.emoji_txt(c, d, 540, 380, "1 UNIT bijli", 110, YEL)
m.emoji_txt(c, d, 540, 510, "kitni der chalega?", 80, YEL, "🤔")
c.alpha_composite(card("🔥", "Geyser", "30 MIN", RED, 6), (-10, 640))
c.alpha_composite(card("💡", "LED Bulb", "4.5 DIN!", GRN, -6), (550, 640))
d = ImageDraw.Draw(c)
vs(d, 540, 980)
m.sticker(d, (60, 1450, 760, 1560), INK, r=50, sh=10, w=6)
m.stext(d, (410, 1505), "Bill ka asli VILLAIN?", 50, YEL, stroke=0)
m.sticker(d, (60, 1600, 470, 1670), WHT, r=34, sh=8, w=5)
m.stext(d, (265, 1635), "@The IOT Engineer", 28, INK, stroke=0)
c.convert("RGB").save(os.path.join(HERE, "thumbnail.jpg"), quality=95)

full = m.background(30)
c = full.resize((1280, int(1280 * 1920 / 1080))).crop((0, 300, 1280, 1020))
d = ImageDraw.Draw(c)
m.sticker(d, (30, 30, 410, 100), PURP, r=34, sh=8, w=5)
m.stext(d, (220, 65), "Bijli Ka Gyaan #4", 36, WHT, stroke=0)
m.stext(d, (40, 200), "1 UNIT bijli", 96, YEL, anchor="lm")
m.stext(d, (40, 320), "kitni der", 96, YEL, anchor="lm")
m.stext(d, (40, 440), "chalega?", 96, YEL, anchor="lm")
m.sticker(d, (40, 580, 560, 670), INK, r=44, sh=8, w=5)
m.stext(d, (300, 625), "Bill ka asli VILLAIN?", 40, YEL, stroke=0)
c.alpha_composite(card("🔥", "Geyser", "30 MIN", RED, 6).resize((380, 476)), (590, 120))
c.alpha_composite(card("💡", "LED Bulb", "4.5 DIN!", GRN, -6).resize((380, 476)), (900, 120))
d = ImageDraw.Draw(c)
vs(d, 950, 370, 0.7)
c.convert("RGB").save(os.path.join(HERE, "thumbnail_16x9.jpg"), quality=95)
print("wrote thumbnails in", HERE)
