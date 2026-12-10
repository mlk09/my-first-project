#!/usr/bin/env python3
"""Second thumbnail pair for the voice version of Bijli Ka Gyaan #4: 'BIJLI BILL ke VILLAIN!' - geyser and AC
sticker cards with 'WANTED'-style red tags, a draining '1 UNIT' battery and the bill emoji. 1080x1920 + 1280x720."""
import importlib.util
import os

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("t45", os.path.join(HERE, "make_thumbnail.py"))
t = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(t)                     # also rewrites thumbnail.jpg / _16x9 (deterministic)
m = t.m
YEL, WHT, INK, RED, BLU, PURP = m.YEL, m.WHT, m.INK, m.RED, m.BLU, m.PURP


def battery_img(level):
    lay = Image.new("RGBA", (720, 260))
    m.battery(lay, 20, 20, 640, 200, level)
    return lay


c = m.background(60).copy()
d = ImageDraw.Draw(c)
m.sticker(d, (290, 200, 790, 280), PURP, r=40, sh=10, w=6)
m.stext(d, (540, 240), "Bijli Ka Gyaan #4", 44, WHT, stroke=0)
m.emoji_txt(c, d, 540, 390, "BIJLI BILL ke", 96, YEL, "🧾")
m.stext(d, (540, 520), "VILLAIN!", 150, RED, stroke=12)
c.alpha_composite(t.card("🔥", "Geyser", "30 MIN", RED, 6), (-10, 650))
c.alpha_composite(t.card("❄", "AC", "40 MIN", BLU, -6), (550, 650))
d = ImageDraw.Draw(c)
c.alpha_composite(battery_img(0.12).resize((600, 216)), (230, 1300))
d = ImageDraw.Draw(c)
m.stext(d, (540, 1565), "1 UNIT me itna hi?! 😱".replace(" 😱", ""), 64, YEL)
m.sticker(d, (60, 1630, 470, 1690), WHT, r=30, sh=8, w=5)
m.stext(d, (265, 1660), "@The IOT Engineer", 28, INK, stroke=0)
c.convert("RGB").save(os.path.join(HERE, "thumbnail_voice.jpg"), quality=95)

full = m.background(60)
c = full.resize((1280, int(1280 * 1920 / 1080))).crop((0, 300, 1280, 1020))
d = ImageDraw.Draw(c)
m.sticker(d, (30, 30, 410, 100), PURP, r=34, sh=8, w=5)
m.stext(d, (220, 65), "Bijli Ka Gyaan #4", 36, WHT, stroke=0)
m.stext(d, (40, 200), "BIJLI BILL ke", 66, YEL, anchor="lm")
m.stext(d, (40, 320), "VILLAIN!", 112, RED, stroke=11, anchor="lm")
c.alpha_composite(battery_img(0.12).resize((500, 180)), (40, 450))
c.alpha_composite(t.card("🔥", "Geyser", "30 MIN", RED, 6).resize((340, 426)), (640, 150))
c.alpha_composite(t.card("❄", "AC", "40 MIN", BLU, -6).resize((340, 426)), (935, 150))
c.convert("RGB").save(os.path.join(HERE, "thumbnail_voice_16x9.jpg"), quality=95)
print("wrote voice thumbnails")
