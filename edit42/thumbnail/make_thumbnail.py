#!/usr/bin/env python3
"""Thumbnails for the bird-on-wire explainer (edit42): big bird on the glowing 11,000 V wire, yellow hook question,
orange '11,000 Volt!', cyan pill. 1080x1920 (words inside y 190..1690) + 1280x720."""
import importlib.util
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
_spec = importlib.util.spec_from_file_location("b42", os.path.join(HERE, "..", "build.py"))
b42 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(b42)
FONT = os.path.join(ROOT, "edit", "assets", "fonts", "Montserrat-Black.ttf")
EMOJI = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"
YEL, WHT, INK, CYAN, ORG, PURP = (255, 214, 10), (255, 255, 255), (15, 18, 26), (60, 220, 255), (255, 150, 40), (130, 60, 255)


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
    im = b42.background()
    lay = Image.new("RGBA", im.size)
    b42.draw_wires(lay, 30)
    b42.draw_bird(lay, 30, b42.BIRD_X, b42.WIRE1, scale=2.1)
    im.alpha_composite(lay)
    out = Image.new("RGBA", im.size, (8, 10, 30, 255))
    out.alpha_composite(im.crop((0, 0, im.width, im.height - 260)), (0, 260))   # push the scene down under the text
    top = im.crop((0, 0, im.width, 260))
    out.alpha_composite(top.transpose(Image.FLIP_TOP_BOTTOM).transpose(Image.FLIP_TOP_BOTTOM), (0, 0))
    return out


base = scene()
W, H = 1080, 1920
c = base.copy()
g = Image.new("L", (1, H))
g.putdata([int(220 * max(0, 1 - (y - 150) / 520)) if y < 700 else 0 for y in range(H)])
c.alpha_composite(Image.merge("RGBA", (*[Image.new("L", (W, H), 0)] * 3, g.resize((W, H)))))
d = ImageDraw.Draw(c)
text(d, (W // 2, 260), "Chidiya ko current", 88, YEL, 10)
text(d, (W // 2 - 40, 370), "kyun nahi lagta?", 88, YEL, 10)
c.alpha_composite(emoji("🤔", 90), (W // 2 - 40 + int(d.textlength("kyun nahi lagta?", font=F(88)) / 2) + 10, 322))
d = ImageDraw.Draw(c)
text(d, (W // 2 - 40, 500), "11,000 VOLT!", 110, ORG, 12)
c.alpha_composite(emoji("⚡", 100), (W // 2 - 40 + int(d.textlength("11,000 VOLT!", font=F(110)) / 2) + 10, 445))
d = ImageDraw.Draw(c)
d.rounded_rectangle((60, 1500, 690, 1600), 50, fill=PURP)
d.text((375, 1550), "Science Explained", font=F(48), fill=WHT, anchor="mm")
d.rounded_rectangle((60, 1615, 470, 1680), 33, fill=WHT)
d.text((265, 1648), "@The IOT Engineer", font=F(28), fill=INK, anchor="mm")
c.convert("RGB").save(os.path.join(HERE, "thumbnail.jpg"), quality=95)
W, H = 1280, 720
c = Image.new("RGBA", (W, H), (8, 10, 30, 255))
right = base.crop((0, 560, 1080, 1440)).resize((720, 587), Image.LANCZOS)    # bird + both wires
c.alpha_composite(b42.background().crop((0, 1200, 1080, 1808)).resize((W, H)))
sh = Image.new("L", (W, 1))
sh.putdata([int(230 * max(0, 1 - x / 700)) for x in range(W)])
c.alpha_composite(Image.merge("RGBA", (*[Image.new("L", (W, H), 0)] * 3, sh.resize((W, H)))))
c.alpha_composite(right, (W - 720, (H - 587) // 2))
d = ImageDraw.Draw(c)
text(d, (40, 90), "Chidiya ko current", 68, YEL, 9, anchor="lm")
text(d, (40, 180), "kyun nahi lagta?", 68, YEL, 9, anchor="lm")
c.alpha_composite(emoji("🤔", 70), (40 + int(d.textlength("kyun nahi lagta?", font=F(68))) + 12, 145))
d = ImageDraw.Draw(c)
text(d, (40, 300), "11,000 VOLT!", 92, ORG, 10, anchor="lm")
c = c.convert("RGBA")
d = ImageDraw.Draw(c)
d.rounded_rectangle((40, 610, 560, 690), 40, fill=PURP)
d.text((300, 650), "Science Explained", font=F(38), fill=WHT, anchor="mm")
c.convert("RGB").save(os.path.join(HERE, "thumbnail_16x9.jpg"), quality=95)
print("wrote thumbnails in", HERE)
