#!/usr/bin/env python3
"""Thumbnails for the 'COMING SOON: AI Guard Robot' teaser (edit50): the user's head photo (OLED eyes + HuskyLens) with
a security-cam grade, red glitch 'COMING SOON', 'AI GUARD ROBOT', a target-lock box on the HuskyLens and a
'Making of' tag. 1080x1920 (words inside y 190..1690) + 1280x720."""
import importlib.util
import os

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("b50", os.path.join(HERE, "..", "build.py"))
m = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(m)
W, H = m.W, m.H
RED, WHT, CYAN, GRN, YEL, INK = m.RED, m.WHT, m.CYAN, m.GRN, m.YEL, m.INK


def glitch_text(d, xy, s, size, col, anchor="mm"):
    for dx, c in ((-7, (255, 0, 60, 200)), (7, (0, 230, 255, 200))):
        d.text((xy[0] + dx, xy[1]), s, font=m.F(size), fill=c, anchor=anchor)
    m.stext(d, xy, s, size, col, anchor=anchor)


def graded(im, w, h, px=0.5, py=0.5, z=1.0):
    c = m.cover(im, w, h, z=z, px=px, py=py)
    a = m.grade(np.array(c), warm=0.3).astype(np.float32) * 1.35
    yy, xx = np.mgrid[0:h, 0:w]
    r = np.sqrt(((xx - w / 2) / (w * 0.7)) ** 2 + ((yy - h / 2) / (h * 0.62)) ** 2)
    a *= np.clip(1.1 - 0.6 * r ** 2, 0.3, 1)[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")


head = m.photo("head")
# 9:16
c = graded(head, W, H, py=0.55, z=1.05)
d = ImageDraw.Draw(c)
for yy in range(0, H, 6):
    d.line((0, yy, W, yy), fill=(0, 0, 0, 30))
shade = Image.new("RGBA", (W, H))
sd = ImageDraw.Draw(shade)
for y in range(0, 700):
    sd.line((0, y, W, y), fill=(0, 0, 0, int(220 * (1 - y / 700))))
c.alpha_composite(shade)
d = ImageDraw.Draw(c)
d.rounded_rectangle((60, 200, 420, 262), 30, fill=(0, 0, 0, 200), outline=CYAN + (255,), width=3)
m.stext(d, (240, 231), "IoT in 20 Seconds", 32, CYAN, stroke=0)
d.ellipse((W - 250, 212, W - 218, 244), fill=RED + (255,))
m.stext(d, (W - 205, 228), "REC", 36, WHT, stroke=3, anchor="lm")
glitch_text(d, (W / 2, 390), "COMING SOON", m.fit(d, "COMING SOON", 150, 930), RED)
m.stext(d, (W / 2 - 50, 540), "AI GUARD ROBOT", 96, WHT)
c.alpha_composite(m.e5.emoji("🤖", 104), (int(W / 2 - 50 + d.textlength("AI GUARD ROBOT", font=m.F(96)) / 2 + 12), 484))
d = ImageDraw.Draw(c)
cx, cy, s = 400, 1110, 200                                   # lock-on box around the HuskyLens in the photo
m.b.corner_frame(d, (cx - s, cy - s, cx + s, cy + s), 1, col=GRN + (255,), w=9, L=80)
d.rounded_rectangle((cx - s, cy + s + 14, cx - s + 330, cy + s + 74), 12, fill=(0, 0, 0, 210))
m.stext(d, (cx - s + 165, cy + s + 44), "AI VISION: ON", 34, GRN, stroke=0)
d.rounded_rectangle((60, 1580, 700, 1680), 50, fill=RED + (255,))
m.stext(d, (330, 1630), "MAKING OF  🛠".replace("  🛠", ""), 52, WHT, stroke=0)
c.alpha_composite(m.e5.emoji("🛠", 70), (600, 1595))
c.convert("RGB").save(os.path.join(HERE, "thumbnail.jpg"), quality=95)

# 16:9
c = Image.new("RGBA", (1280, 720), (6, 8, 14, 255))
ph = graded(head, 640, 720, py=0.5, z=1.15)
c.alpha_composite(ph, (640, 0))
fade = Image.new("RGBA", (260, 720))
fd = ImageDraw.Draw(fade)
for x in range(260):
    fd.line((x, 0, x, 720), fill=(6, 8, 14, int(255 * (1 - x / 260))))
c.alpha_composite(fade, (640, 0))
d = ImageDraw.Draw(c)
for yy in range(0, 720, 5):
    d.line((0, yy, 1280, yy), fill=(0, 0, 0, 30))
d.rounded_rectangle((40, 40, 380, 100), 30, fill=(0, 0, 0, 200), outline=CYAN + (255,), width=3)
m.stext(d, (210, 70), "IoT in 20 Seconds", 30, CYAN, stroke=0)
glitch_text(d, (40, 230), "COMING", 130, RED, anchor="lm")
glitch_text(d, (40, 360), "SOON", 130, RED, anchor="lm")
m.stext(d, (40, 490), "AI GUARD ROBOT", 66, WHT, anchor="lm")
c.alpha_composite(m.e5.emoji("🤖", 72), (40 + int(d.textlength("AI GUARD ROBOT", font=m.F(66))) + 12, 452))
d = ImageDraw.Draw(c)
d.rounded_rectangle((40, 580, 400, 660), 40, fill=RED + (255,))
m.stext(d, (220, 620), "MAKING OF", 44, WHT, stroke=0)
m.b.corner_frame(d, (840, 380, 1180, 700), 1, col=GRN + (255,), w=7, L=60)
c.convert("RGB").save(os.path.join(HERE, "thumbnail_16x9.jpg"), quality=95)
print("wrote thumbnails in", HERE)
