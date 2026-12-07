#!/usr/bin/env python3
"""Thumbnail for the voice-over bird short (edit42 VOICE): the ZAP moment (bird + lightning to the second wire,
yellow glow), big '11,000 VOLT' question, 'Bijli Ka Gyaan #1' series tag. 1080x1920 (words inside y 190..1690)
+ 1280x720. Writes thumbnail_voice.jpg + thumbnail_voice_16x9.jpg."""
import importlib.util
import os

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
_spec = importlib.util.spec_from_file_location("b42", os.path.join(HERE, "..", "build.py"))
b42 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(b42)
FONT = os.path.join(ROOT, "edit", "assets", "fonts", "Montserrat-Black.ttf")
EMOJI = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"
YEL, WHT, INK, ORG, RED, PURP = (255, 214, 10), (255, 255, 255), (15, 18, 26), (255, 150, 40), (255, 70, 70), (130, 60, 255)


def F(s):
    return ImageFont.truetype(FONT, s)


def emoji(ch, size, ang=0):
    im = Image.new("RGBA", (150, 150))
    ImageDraw.Draw(im).text((8, 8), ch, font=ImageFont.truetype(EMOJI, 109), embedded_color=True)
    im = im.crop(im.getbbox()).resize((size, size), Image.LANCZOS)
    return im.rotate(ang, expand=True, resample=Image.BICUBIC)


def text(d, xy, s, size, fill, stroke=10, anchor="mm"):
    d.text(xy, s, font=F(size), fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=(0, 0, 0))


def scene():
    """Bird on the top wire, a big lightning bolt from it down to the lower wire, warm glow."""
    im = b42.background()
    lay = Image.new("RGBA", im.size)
    b42.draw_wires(lay, 30)
    x, y = b42.BIRD_X, b42.WIRE1
    g = Image.new("RGBA", im.size)
    ImageDraw.Draw(g).ellipse((x - 380, y - 520, x + 380, y + 360), fill=(255, 220, 90, 150))
    lay.alpha_composite(g.filter(ImageFilter.GaussianBlur(90)))
    b42.draw_bird(lay, 31, x, y, scale=2.0, shocked=1.0)
    b42.zap(lay, 7, x + 120, b42.wire_y(x + 120, y) - 30, x + 150, b42.wire_y(x + 150, b42.WIRE2), 1.0)
    b42.zap(lay, 11, x + 120, b42.wire_y(x + 120, y) - 30, x + 150, b42.wire_y(x + 150, b42.WIRE2), 1.0)
    im.alpha_composite(lay)
    out = Image.new("RGBA", im.size, (8, 10, 30, 255))
    out.alpha_composite(im.crop((0, 0, im.width, im.height - 300)), (0, 300))
    return out


base = scene()
W, H = 1080, 1920
c = base.copy()
g = Image.new("L", (1, H))
g.putdata([int(225 * max(0, 1 - (y - 160) / 520)) if y < 720 else 0 for y in range(H)])
c.alpha_composite(Image.merge("RGBA", (*[Image.new("L", (W, H), 0)] * 3, g.resize((W, H)))))
d = ImageDraw.Draw(c)
d.rounded_rectangle((W / 2 - 250, 200, W / 2 + 250, 270), 35, fill=PURP)
d.text((W / 2, 235), "Bijli Ka Gyaan #1", font=F(40), fill=WHT, anchor="mm")
text(d, (W // 2, 360), "11,000 VOLT", 128, YEL, 13)
text(d, (W // 2 - 40, 490), "aur chidiya ZINDA?", 80, WHT, 10)
c.alpha_composite(emoji("😱", 84), (W // 2 - 40 + int(d.textlength("aur chidiya ZINDA?", font=F(80)) / 2) + 10, 445))
d = ImageDraw.Draw(c)
d.rounded_rectangle((60, 1500, 690, 1600), 50, fill=RED)
d.text((375, 1550), "Raaz jaano 20 sec me!", font=F(44), fill=WHT, anchor="mm")
d.rounded_rectangle((60, 1615, 470, 1680), 33, fill=WHT)
d.text((265, 1648), "@The IOT Engineer", font=F(28), fill=INK, anchor="mm")
c.convert("RGB").save(os.path.join(HERE, "thumbnail_voice.jpg"), quality=95)

W, H = 1280, 720
c = Image.new("RGBA", (W, H), (8, 10, 30, 255))
c.alpha_composite(b42.background().crop((0, 1200, 1080, 1808)).resize((W, H)))
right = base.crop((40, 740, 1080, 1590)).resize((734, 600), Image.LANCZOS)
sh = Image.new("L", (W, 1))
sh.putdata([int(235 * max(0, 1 - x / 720)) for x in range(W)])
c.alpha_composite(right, (W - 734, 60))
c.alpha_composite(Image.merge("RGBA", (*[Image.new("L", (W, H), 0)] * 3, sh.resize((W, H)))))
d = ImageDraw.Draw(c)
d.rounded_rectangle((40, 40, 420, 100), 30, fill=PURP)
d.text((230, 70), "Bijli Ka Gyaan #1", font=F(34), fill=WHT, anchor="mm")
text(d, (40, 200), "11,000 VOLT", 110, YEL, 11, anchor="lm")
text(d, (40, 320), "aur chidiya ZINDA?", 64, WHT, 8, anchor="lm")
c.alpha_composite(emoji("😱", 70), (40 + int(d.textlength("aur chidiya ZINDA?", font=F(64))) + 12, 285))
d = ImageDraw.Draw(c)
d.rounded_rectangle((40, 610, 560, 690), 40, fill=RED)
d.text((300, 650), "Raaz jaano 20 sec me!", font=F(36), fill=WHT, anchor="mm")
c.convert("RGB").save(os.path.join(HERE, "thumbnail_voice_16x9.jpg"), quality=95)
print("wrote voice thumbnails in", HERE)
