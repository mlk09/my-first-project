#!/usr/bin/env python3
"""Thumbnails for Bijli Ka Gyaan #2 (edit43): big glowing 3-pin plug with the earth pin circled, 'Plug me 3 pin
KYUN?', 'Ye wala MOTA kyun?', series tag. 1080x1920 (words inside y 190..1690) + 1280x720."""
import importlib.util
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
_spec = importlib.util.spec_from_file_location("b43", os.path.join(HERE, "..", "build.py"))
b43 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(b43)
FONT = os.path.join(ROOT, "edit", "assets", "fonts", "Montserrat-Black.ttf")
EMOJI = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"
YEL, WHT, INK, GRN, RED, PURP = (255, 214, 10), (255, 255, 255), (15, 18, 26), (60, 235, 120), (255, 70, 70), (130, 60, 255)


def F(s):
    return ImageFont.truetype(FONT, s)


def emoji(ch, size, ang=0):
    im = Image.new("RGBA", (150, 150))
    ImageDraw.Draw(im).text((8, 8), ch, font=ImageFont.truetype(EMOJI, 109), embedded_color=True)
    im = im.crop(im.getbbox()).resize((size, size), Image.LANCZOS)
    return im.rotate(ang, expand=True, resample=Image.BICUBIC)


def text(d, xy, s, size, fill, stroke=10, anchor="mm"):
    d.text(xy, s, font=F(size), fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=(0, 0, 0))


def plug_img(size_scale):
    lay = Image.new("RGBA", (1080, 1080))
    pins = b43.plug_front(lay, 540, 540, size_scale, 0, hi=("E", "L", "N"))
    d = ImageDraw.Draw(lay)
    ex, ey, r = pins["E"]
    d.ellipse((ex - r * 2.0, ey - r * 2.0, ex + r * 2.0, ey + r * 2.0), outline=YEL + (255,), width=14)
    return lay


bg = Image.fromarray(np.clip(b43.j2d.background(0), 0, 255).astype(np.uint8)).convert("RGBA")
W, H = 1080, 1920
c = bg.resize((W, H))
c.alpha_composite(plug_img(1.4), (0, 560))
d = ImageDraw.Draw(c)
d.rounded_rectangle((W / 2 - 250, 200, W / 2 + 250, 270), 35, fill=PURP)
d.text((W / 2, 235), "Bijli Ka Gyaan #2", font=F(40), fill=WHT, anchor="mm")
text(d, (W // 2 - 40, 365), "Plug me 3 pin KYUN?", 76, YEL, 10)
c.alpha_composite(emoji("🔌", 76), (W // 2 - 40 + int(d.textlength("Plug me 3 pin KYUN?", font=F(76)) / 2) + 10, 326))
d = ImageDraw.Draw(c)
text(d, (W // 2 - 40, 490), "Ye wala MOTA kyun?", 80, GRN, 10)
c.alpha_composite(emoji("🤔", 84), (W // 2 - 40 + int(d.textlength("Ye wala MOTA kyun?", font=F(80)) / 2) + 10, 445))
d = ImageDraw.Draw(c)
d.rounded_rectangle((60, 1500, 690, 1600), 50, fill=RED)
d.text((375, 1550), "Jawab: suraksha!", font=F(48), fill=WHT, anchor="mm")
d.rounded_rectangle((60, 1615, 470, 1680), 33, fill=WHT)
d.text((265, 1648), "@The IOT Engineer", font=F(28), fill=INK, anchor="mm")
c.convert("RGB").save(os.path.join(HERE, "thumbnail.jpg"), quality=95)
W, H = 1280, 720
c = bg.resize((W, int(W * 1920 / 1080))).crop((0, 0, W, H))
p = plug_img(1.25).resize((720, 720), Image.LANCZOS)
c.alpha_composite(p, (W - 690, 0))
d = ImageDraw.Draw(c)
d.rounded_rectangle((40, 40, 420, 100), 30, fill=PURP)
d.text((230, 70), "Bijli Ka Gyaan #2", font=F(34), fill=WHT, anchor="mm")
text(d, (40, 200), "Plug me 3 pin", 84, YEL, 10, anchor="lm")
text(d, (40, 305), "KYUN?", 110, YEL, 11, anchor="lm")
text(d, (40, 430), "Ye MOTA kyun?", 64, GRN, 8, anchor="lm")
c.alpha_composite(emoji("🤔", 70), (40 + int(d.textlength("Ye MOTA kyun?", font=F(64))) + 12, 395))
d = ImageDraw.Draw(c)
d.rounded_rectangle((40, 610, 500, 690), 40, fill=RED)
d.text((270, 650), "Jawab: suraksha!", font=F(38), fill=WHT, anchor="mm")
c.convert("RGB").save(os.path.join(HERE, "thumbnail_16x9.jpg"), quality=95)
print("wrote thumbnails in", HERE)
