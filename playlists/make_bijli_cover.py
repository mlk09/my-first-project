#!/usr/bin/env python3
"""Playlist cover for 'Bijli Ka Gyaan ⚡' (1280x720 + 1:1 2048 variant): night-city electric scene from edit42
(glowing wires + bird), big neon title with a lightning bolt, a glowing bulb, subtitle and channel tag."""
import importlib.util
import math
import os

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
_spec = importlib.util.spec_from_file_location("b42", os.path.join(ROOT, "edit42", "build.py"))
b42 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(b42)
FONT = os.path.join(ROOT, "edit", "assets", "fonts", "Montserrat-Black.ttf")
EMOJI = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"
YEL, WHT, INK, CYAN, PURP = (255, 214, 10), (255, 255, 255), (15, 18, 26), (60, 220, 255), (130, 60, 255)


def F(s):
    return ImageFont.truetype(FONT, s)


def emoji(ch, size, ang=0):
    im = Image.new("RGBA", (150, 150))
    ImageDraw.Draw(im).text((8, 8), ch, font=ImageFont.truetype(EMOJI, 109), embedded_color=True)
    im = im.crop(im.getbbox()).resize((size, size), Image.LANCZOS)
    return im.rotate(ang, expand=True, resample=Image.BICUBIC)


def glow_text(c, xy, s, size, fill, glow, anchor="lm", stroke=10):
    g = Image.new("RGBA", c.size)
    ImageDraw.Draw(g).text(xy, s, font=F(size), fill=glow + (255,), anchor=anchor, stroke_width=stroke + 8, stroke_fill=glow + (255,))
    c.alpha_composite(g.filter(ImageFilter.GaussianBlur(18)))
    ImageDraw.Draw(c).text(xy, s, font=F(size), fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=(0, 0, 0))


def scene():
    im = b42.background()
    lay = Image.new("RGBA", im.size)
    b42.draw_wires(lay, 30)
    b42.draw_bird(lay, 30, 760, b42.WIRE1, scale=1.0)
    im.alpha_composite(lay)
    return im


def cover(W, H, out):
    s = scene()
    c = Image.new("RGBA", (W, H), (8, 10, 30, 255))
    bg = s.crop((0, 380, 1080, 380 + int(1080 * H / W))).resize((W, H), Image.LANCZOS)
    c.alpha_composite(bg)
    sh = Image.new("L", (W, 1))
    sh.putdata([int(225 * max(0, 1 - x / (W * 0.62))) for x in range(W)])
    c.alpha_composite(Image.merge("RGBA", (*[Image.new("L", (W, H), 0)] * 3, sh.resize((W, H)))))
    k = W / 1280
    # glowing bulb top-right
    g = Image.new("RGBA", c.size)
    ImageDraw.Draw(g).ellipse((W - 330 * k, 20 * k, W - 50 * k, 300 * k), fill=(255, 210, 90, 170))
    c.alpha_composite(g.filter(ImageFilter.GaussianBlur(50 * k)))
    c.alpha_composite(emoji("💡", int(190 * k), -10), (int(W - 290 * k), int(55 * k)))
    d = ImageDraw.Draw(c)
    d.rounded_rectangle((50 * k, 70 * k, 470 * k, 130 * k), int(30 * k), fill=PURP)
    d.text((260 * k, 100 * k), "SCIENCE SERIES", font=F(int(34 * k)), fill=WHT, anchor="mm")
    glow_text(c, (50 * k, 230 * k), "BIJLI KA", int(118 * k), WHT, (60, 160, 255), stroke=int(9 * k))
    glow_text(c, (50 * k, 370 * k), "GYAAN", int(150 * k), YEL, (255, 150, 30), stroke=int(11 * k))
    d = ImageDraw.Draw(c)
    tw = d.textlength("GYAAN", font=F(int(150 * k)))
    c.alpha_composite(emoji("⚡", int(150 * k), 8), (int(50 * k + tw + 14 * k), int(290 * k)))
    d = ImageDraw.Draw(c)
    d.text((54 * k, 475 * k), "Roz ke sawaal, 30 sec me jawab", font=F(int(40 * k)), fill=(210, 225, 255), anchor="lm",
           stroke_width=int(4 * k), stroke_fill=(0, 0, 0))
    d.rounded_rectangle((50 * k, 600 * k, 460 * k, 670 * k), int(35 * k), fill=WHT)
    d.text((255 * k, 635 * k), "@The IOT Engineer", font=F(int(32 * k)), fill=INK, anchor="mm")
    c.convert("RGB").save(out, quality=95)


cover(1280, 720, os.path.join(HERE, "bijli-ka-gyaan-cover.jpg"))
cover(2560, 1440, os.path.join(HERE, "bijli-ka-gyaan-cover-2560.jpg"))
print("done")
