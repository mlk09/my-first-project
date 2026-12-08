#!/usr/bin/env python3
"""Second thumbnail for Bijli Ka Gyaan #2 (voice version): side view of the plug going into the socket with only the
glowing EARTH pin touching, red/yellow 'MOTA pin = Jaan bachata hai!', MCB TRIP chip, series tag.
1080x1920 (words inside y 190..1690) + 1280x720 -> thumbnail_voice.jpg, thumbnail_voice_16x9.jpg."""
import importlib.util
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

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


def side_scene():
    lay = Image.new("RGBA", (1080, 1920))
    f = next(f for f in range(b43.S_IN, b43.S_IN + 60) if b43.side_insert(Image.new("RGBA", (1080, 1920)), f)[0]["E"])
    b43.side_insert(lay, f + 3)
    g = Image.new("RGBA", lay.size)
    ImageDraw.Draw(g).ellipse((620, 640, 1080, 960), fill=(60, 235, 120, 130))
    lay.alpha_composite(g.filter(ImageFilter.GaussianBlur(60)))
    return lay.crop((0, 620, 1080, 1260))                      # plug + socket band


bg = Image.fromarray(np.clip(b43.j2d.background(0), 0, 255).astype(np.uint8)).convert("RGBA")
scene = side_scene()
W, H = 1080, 1920
c = bg.resize((W, H))
c.alpha_composite(scene.resize((1080, 640)), (0, 760))
d = ImageDraw.Draw(c)
d.rounded_rectangle((W / 2 - 250, 200, W / 2 + 250, 270), 35, fill=PURP)
d.text((W / 2, 235), "Bijli Ka Gyaan #2", font=F(40), fill=WHT, anchor="mm")
text(d, (W // 2, 370), "MOTA PIN", 140, YEL, 13)
text(d, (W // 2 - 40, 510), "= Jaan bachata hai!", 74, GRN, 10)
c.alpha_composite(emoji("🛡️", 80), (W // 2 - 40 + int(d.textlength("= Jaan bachata hai!", font=F(74)) / 2) + 10, 468))
d = ImageDraw.Draw(c)
d.rounded_rectangle((W / 2 - 300, 640, W / 2 + 300, 730), 45, fill=(10, 14, 24, 235), outline=GRN, width=5)
d.text((W / 2, 685), "Sabse PEHLE judta hai", font=F(44), fill=GRN, anchor="mm")
d.rounded_rectangle((60, 1500, 690, 1600), 50, fill=RED)
d.text((375, 1550), "Plug me 3 pin kyun?", font=F(46), fill=WHT, anchor="mm")
d.rounded_rectangle((60, 1615, 470, 1680), 33, fill=WHT)
d.text((265, 1648), "@The IOT Engineer", font=F(28), fill=INK, anchor="mm")
c.alpha_composite(emoji("⚡", 150, -12), (W - 230, 1450))
c.convert("RGB").save(os.path.join(HERE, "thumbnail_voice.jpg"), quality=95)
W, H = 1280, 720
c = bg.resize((W, int(W * 1920 / 1080))).crop((0, 0, W, H))
c.alpha_composite(scene.resize((760, 450)), (W - 760, 200))
d = ImageDraw.Draw(c)
d.rounded_rectangle((40, 40, 420, 100), 30, fill=PURP)
d.text((230, 70), "Bijli Ka Gyaan #2", font=F(34), fill=WHT, anchor="mm")
text(d, (40, 200), "MOTA PIN", 118, YEL, 12, anchor="lm")
text(d, (40, 320), "= Jaan bachata hai!", 58, GRN, 8, anchor="lm")
c.alpha_composite(emoji("🛡️", 64), (40 + int(d.textlength("= Jaan bachata hai!", font=F(58))) + 12, 288))
d = ImageDraw.Draw(c)
d.rounded_rectangle((40, 610, 530, 690), 40, fill=RED)
d.text((285, 650), "Plug me 3 pin kyun?", font=F(36), fill=WHT, anchor="mm")
c.convert("RGB").save(os.path.join(HERE, "thumbnail_voice_16x9.jpg"), quality=95)
print("wrote voice thumbnails in", HERE)
