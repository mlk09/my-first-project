#!/usr/bin/env python3
"""Thumbnails for Bijli Ka Gyaan #3 (edit44): big glowing tripped MCB with sparks, 'MCB baar-baar TRIP kyun?',
series tag. 1080x1920 (words inside y 190..1690) + 1280x720."""
import importlib.util
import math
import os
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
_spec = importlib.util.spec_from_file_location("b44", os.path.join(HERE, "..", "build.py"))
b44 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(b44)
FONT = os.path.join(ROOT, "edit", "assets", "fonts", "Montserrat-Black.ttf")
EMOJI = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"
YEL, WHT, INK, GRN, RED, PURP = (255, 214, 10), (255, 255, 255), (15, 18, 26), (60, 235, 120), (255, 70, 70), (130, 60, 255)


def F(s):
    return ImageFont.truetype(FONT, s)


def emoji(ch, size):
    im = Image.new("RGBA", (150, 150))
    ImageDraw.Draw(im).text((8, 8), ch, font=ImageFont.truetype(EMOJI, 109), embedded_color=True)
    return im.crop(im.getbbox()).resize((size, size), Image.LANCZOS)


def text(d, xy, s, size, fill, stroke=10, anchor="mm"):
    d.text(xy, s, font=F(size), fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=(0, 0, 0))


def mcb_img(s):
    lay = Image.new("RGBA", (1080, 1080))
    x, y = 540 - 110 * s, 540 - 190 * s
    b44.mcb(lay, x, y, s, False, 0, trip_flash=1.0)
    rnd = random.Random(3)
    g = Image.new("RGBA", lay.size)
    gd = ImageDraw.Draw(g)
    cx, cy = 540 + 70 * s, 540 - 150 * s
    for _ in range(26):                                     # sparks burst from the top corner
        a = rnd.uniform(-math.pi, 0.3)
        r1, r2 = rnd.uniform(20, 60) * s, rnd.uniform(110, 230) * s
        gd.line((cx + r1 * math.cos(a), cy + r1 * math.sin(a), cx + r2 * math.cos(a), cy + r2 * math.sin(a)),
                fill=(255, 230, 120, 255), width=int(rnd.uniform(4, 9)))
    lay.alpha_composite(g.filter(ImageFilter.GaussianBlur(8)))
    lay.alpha_composite(g)
    return lay


bg = Image.fromarray(np.clip(b44.e43.j2d.background(0), 0, 255).astype(np.uint8)).convert("RGBA")
W, H = 1080, 1920
c = bg.resize((W, H))
c.alpha_composite(mcb_img(1.55), (0, 560))
d = ImageDraw.Draw(c)
d.rounded_rectangle((W / 2 - 250, 200, W / 2 + 250, 270), 35, fill=PURP)
d.text((W / 2, 235), "Bijli Ka Gyaan #3", font=F(40), fill=WHT, anchor="mm")
text(d, (W // 2, 370), "MCB baar-baar", 92, YEL, 10)
text(d, (W // 2 - 40, 490), "TRIP kyun?", 110, RED, 11)
c.alpha_composite(emoji("😤", 96), (W // 2 - 40 + int(d.textlength("TRIP kyun?", font=F(110)) / 2) + 12, 440))
d = ImageDraw.Draw(c)
d.rounded_rectangle((60, 1500, 700, 1600), 50, fill=GRN)
d.text((380, 1550), "2 asli reason!", font=F(52), fill=INK, anchor="mm")
d.rounded_rectangle((60, 1615, 470, 1680), 33, fill=WHT)
d.text((265, 1648), "@The IOT Engineer", font=F(28), fill=INK, anchor="mm")
c.convert("RGB").save(os.path.join(HERE, "thumbnail.jpg"), quality=95)

W, H = 1280, 720
c = bg.resize((W, int(W * 1920 / 1080))).crop((0, 0, W, H))
c.alpha_composite(mcb_img(1.35).resize((720, 720), Image.LANCZOS), (W - 680, 10))
d = ImageDraw.Draw(c)
d.rounded_rectangle((40, 40, 420, 100), 30, fill=PURP)
d.text((230, 70), "Bijli Ka Gyaan #3", font=F(34), fill=WHT, anchor="mm")
text(d, (40, 205), "MCB baar-baar", 80, YEL, 10, anchor="lm")
text(d, (40, 330), "TRIP kyun?", 112, RED, 11, anchor="lm")
c.alpha_composite(emoji("😤", 90), (40 + int(d.textlength("TRIP kyun?", font=F(112))) + 14, 285))
d = ImageDraw.Draw(c)
d.rounded_rectangle((40, 600, 470, 680), 40, fill=GRN)
d.text((255, 640), "2 asli reason!", font=F(42), fill=INK, anchor="mm")
c.convert("RGB").save(os.path.join(HERE, "thumbnail_16x9.jpg"), quality=95)
print("wrote thumbnails in", HERE)
