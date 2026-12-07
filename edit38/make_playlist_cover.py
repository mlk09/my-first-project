#!/usr/bin/env python3
"""Playlist cover: "Python Interview Questions & Programs (Hindi) | Coding Practice" (1280x720, aurora look).

Usage:  python3 edit38/make_playlist_cover.py
"""
import os

from PIL import Image, ImageDraw

import make_thumbnail as th

mb, bs, p4 = th.mb, th.bs, th.p4
WHITE, YEL, GREEN = th.WHITE, th.YEL, th.GREEN
CAP, MONO = th.CAP, th.MONO

QUESTIONS = [("1", "Add 2 Numbers", (90, 200, 255)), ("2", "Even or Odd", (120, 230, 150)),
             ("3", "Swap Numbers", (255, 190, 70)), ("4", "Factorial", (255, 120, 200)),
             ("5", "Palindrome", (170, 140, 255)), ("6", "Prime Number", (255, 110, 110))]


def q_card(num, label, col, w=440, h=66):
    im = Image.new("RGBA", (w + 30, h + 30))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((15, 15, 15 + w, 15 + h), h // 2, fill=(14, 16, 32, 235), outline=col, width=4)
    r = h // 2 - 7
    cx, cy = 15 + h // 2, 15 + h // 2
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=col)
    d.text((cx, cy + 1), num, font=mb.font(mb.BALOO, 34, "ExtraBold"), fill=(14, 16, 32), anchor="mm")
    d.text((15 + h + 14, cy + 1), label, font=mb.font(CAP, 34), fill=WHITE, anchor="lm")
    d.text((15 + w - 30, cy), "?", font=mb.font(mb.BALOO, 40, "ExtraBold"), fill=col, anchor="mm")
    return p4.glow(im, col, 8)


def cover():
    W, H = 1280, 720
    im = th.grid_bg(W, H, 64)
    th.glow_spot(im, 330, 330, 340, (120, 90, 255), 55)
    th.glow_spot(im, 980, 330, 320, (40, 220, 190), 45)
    mb.paste_c(im, th.badge("PYTHON KI PATHSHALA", 26), 190, 48)
    mb.paste_c(im, th.text("PYTHON", 104, WHITE, stroke=8, extrude=6), 330, 150, -2)
    mb.paste_c(im, th.text("INTERVIEW", 92, YEL, extrude=7, ecol=(150, 95, 0)), 330, 270, -2)
    mb.paste_c(im, th.text("QUESTIONS", 92, YEL, extrude=7, ecol=(150, 95, 0)), 330, 375, -2)
    mb.paste_c(im, th.text("& PROGRAMS (Hindi)", 44, WHITE, stroke=6, extrude=4), 330, 470, -2)
    rb = mb.ribbon([("CODING PRACTICE", (20, 20, 20), False)], mb.font(mb.BALOO, 44, "ExtraBold"), 80, 28, fill=YEL)
    mb.paste_c(im, rb, 330, 565, 2)
    mb.paste_c(im, th.chip("15 sec", GREEN, 30), 205, 665)
    mb.paste_c(im, th.chip("roz 1 sawaal", (90, 200, 255), 30), 445, 665)
    for k, (num, label, col) in enumerate(QUESTIONS):
        mb.paste_c(im, q_card(num, label, col), 930 - (12 if k % 2 else 0), 95 + 80 * k)
    mb.paste_c(im, mb.mascot(190), 1180, 615)
    mb.paste_c(im, mb.bubble("Crack karo!", mb.font(mb.BALOO, 32, "ExtraBold"), 16), 930, 640)
    return im.convert("RGB")


if __name__ == "__main__":
    os.makedirs(th.OUT, exist_ok=True)
    out = os.path.join(th.OUT, "Playlist_Python_Interview_Questions_cover_1280x720.jpg")
    cover().save(out, quality=94)
    print(out)
