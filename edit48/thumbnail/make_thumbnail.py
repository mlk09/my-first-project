#!/usr/bin/env python3
"""Thumbnails for Bijli Ka Gyaan #7 (edit48): cinematic background, 'Kitna CURRENT jaan le sakta hai?', 10 mA
(haath chipak) vs 100 mA (jaan ka khatra) cards. 1080x1920 (words inside y 190..1690) + 1280x720."""
import importlib.util
import os

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("b48", os.path.join(HERE, "..", "build.py"))
m = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(m)
YEL, WHT, INK, RED, GRN, PURP, ORG = m.YEL, m.WHT, m.INK, m.RED, m.GRN, m.PURP, m.ORG


def card(em, name, val, col, ang):
    lay = Image.new("RGBA", (500, 640))
    d = ImageDraw.Draw(lay)
    m.sticker(d, (20, 20, 470, 600), WHT, r=40, sh=20, w=10)
    d.rounded_rectangle((30, 30, 460, 140), 32, fill=col + (255,))
    d.line((30, 140, 460, 140), fill=INK, width=10)
    m.stext(d, (245, 85), name, m.fit(d, name, 64, 380), WHT, stroke=6)
    ei = m.emoji_fit(em, 260)
    lay.alpha_composite(ei, (int(245 - ei.width / 2), 175))
    d = ImageDraw.Draw(lay)
    m.sticker(d, (50, 450, 440, 570), YEL, r=40, sh=10, w=7)
    m.stext(d, (245, 510), val, m.fit(d, val, 72, 350), INK, stroke=0)
    return lay.rotate(ang, expand=True, resample=Image.BICUBIC)


def vs(d, x, y, s=1.0):
    d.ellipse((x - 85 * s + 10, y - 85 * s + 10, x + 85 * s + 10, y + 85 * s + 10), fill=INK)
    d.ellipse((x - 85 * s, y - 85 * s, x + 85 * s, y + 85 * s), fill=RED, outline=INK, width=8)
    m.stext(d, (x, y), "VS", 80 * s, WHT, stroke=0)


def ghost_plug(size):
    lay = Image.new("RGBA", (size * 2, size))
    lay.alpha_composite(m.e5.emoji("🔌", size), (0, 0))
    lay.alpha_composite(m.e5.emoji("👻", int(size * 0.85)), (int(size * 0.95), int(size * 0.05)))
    return lay


c = m.cine.frame_bg(40, "inverter")
d = ImageDraw.Draw(c)
m.sticker(d, (290, 200, 790, 280), PURP, r=40, sh=10, w=6)
m.stext(d, (540, 240), "Bijli Ka Gyaan #7", 44, WHT, stroke=0)
m.stext(d, (540, 380), "Kitna CURRENT", 96, YEL)
m.emoji_txt(c, d, 540, 510, "jaan le sakta hai?", 80, WHT, "😱")
c.alpha_composite(card("✋", "10 mA", "CHIPAK!", YEL, 6), (-10, 640))
c.alpha_composite(card("💔", "100 mA", "JAAN!", RED, -6), (550, 640))
d = ImageDraw.Draw(c)
vs(d, 540, 980)
m.sticker(d, (60, 1450, 820, 1560), INK, r=50, sh=10, w=6)
m.stext(d, (440, 1505), "Sirf 0.1 Ampere!", 56, YEL, stroke=0)
m.sticker(d, (60, 1600, 470, 1670), WHT, r=34, sh=8, w=5)
m.stext(d, (265, 1635), "@The IOT Engineer", 28, INK, stroke=0)
c.convert("RGB").save(os.path.join(HERE, "thumbnail.jpg"), quality=95)

full = m.cine.frame_bg(40, "inverter")
c = full.resize((1280, int(1280 * 1920 / 1080))).crop((0, 380, 1280, 1100))
d = ImageDraw.Draw(c)
m.sticker(d, (30, 30, 410, 100), PURP, r=34, sh=8, w=5)
m.stext(d, (220, 65), "Bijli Ka Gyaan #7", 36, WHT, stroke=0)
m.stext(d, (40, 190), "Kitna CURRENT", 66, YEL, anchor="lm")
m.stext(d, (40, 300), "jaan le", 76, WHT, anchor="lm")
m.stext(d, (40, 430), "sakta hai?", 100, RED, stroke=11, anchor="lm")
c.alpha_composite(card("✋", "10 mA", "CHIPAK!", YEL, 6).resize((300, 376)), (650, 170))
c.alpha_composite(card("💔", "100 mA", "JAAN!", RED, -6).resize((300, 376)), (950, 170))
d = ImageDraw.Draw(c)
vs(d, 950, 370, 0.6)
c.convert("RGB").save(os.path.join(HERE, "thumbnail_16x9.jpg"), quality=95)
print("wrote thumbnails in", HERE)
