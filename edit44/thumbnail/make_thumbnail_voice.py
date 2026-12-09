#!/usr/bin/env python3
"""Second thumbnail pair for the voice version of Bijli Ka Gyaan #3: Geyser + Heater = TRIP! equation over a red
tripped MCB and a maxed-out current meter. 1080x1920 (words inside y 190..1690) + 1280x720."""
import os

from PIL import Image, ImageDraw

import importlib.util

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("t44", os.path.join(HERE, "make_thumbnail.py"))
t = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(t)                     # also rewrites thumbnail.jpg / _16x9 (deterministic)
b44 = t.b44
F, emoji, text = t.F, t.emoji, t.text
YEL, WHT, INK, GRN, RED, PURP = t.YEL, t.WHT, t.INK, t.GRN, t.RED, t.PURP


def meter_img():
    lay = Image.new("RGBA", (700, 520))
    b44.meter(lay, 350, 300, 260, 36.0)
    return lay


W, H = 1080, 1920
c = t.bg.resize((W, H))
d = ImageDraw.Draw(c)
d.rounded_rectangle((W / 2 - 250, 200, W / 2 + 250, 270), 35, fill=PURP)
d.text((W / 2, 235), "Bijli Ka Gyaan #3", font=F(40), fill=WHT, anchor="mm")
c.alpha_composite(emoji("🚿", 220), (90, 330))
text(d, (W / 2, 440), "+", 150, YEL, 10)
c.alpha_composite(emoji("🔥", 220), (W - 310, 330))
text(d, (W / 2, 660), "= MCB TRIP!", 104, RED, 11)
c.alpha_composite(t.mcb_img(1.55).resize((760, 760)), (-150, 760))
c.alpha_composite(meter_img().resize((600, 446)), (470, 930))
d = ImageDraw.Draw(c)
text(d, (W / 2, 1440), "Overload ya Short?", 76, YEL, 10)
d.rounded_rectangle((60, 1530, 760, 1620), 45, fill=GRN)
d.text((410, 1575), "Bypass mat karna!", font=F(46), fill=INK, anchor="mm")
d.rounded_rectangle((60, 1630, 470, 1690), 30, fill=WHT)
d.text((265, 1660), "@The IOT Engineer", font=F(28), fill=INK, anchor="mm")
c.convert("RGB").save(os.path.join(HERE, "thumbnail_voice.jpg"), quality=95)

W, H = 1280, 720
c = t.bg.resize((W, int(W * 1920 / 1080))).crop((0, 0, W, H))
d = ImageDraw.Draw(c)
d.rounded_rectangle((40, 40, 420, 100), 30, fill=PURP)
d.text((230, 70), "Bijli Ka Gyaan #3", font=F(34), fill=WHT, anchor="mm")
c.alpha_composite(emoji("🚿", 150), (50, 140))
text(d, (290, 215), "+", 110, YEL, 9)
c.alpha_composite(emoji("🔥", 150), (360, 140))
text(d, (40, 390), "= MCB TRIP!", 104, RED, 11, anchor="lm")
c.alpha_composite(t.mcb_img(1.55).resize((720, 720)), (W - 640, 0))
d = ImageDraw.Draw(c)
d.rounded_rectangle((40, 600, 560, 680), 40, fill=GRN)
d.text((300, 640), "Overload ya Short?", font=F(40), fill=INK, anchor="mm")
c.convert("RGB").save(os.path.join(HERE, "thumbnail_voice_16x9.jpg"), quality=95)
print("wrote voice thumbnails")
