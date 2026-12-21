#!/usr/bin/env python3
"""Make the PVX link-preview images in images/pvx/.

Two versions, both from old pensamplivox.com art saved from the Web Archive
(images/pvx/logos/):
  triangle (default) -> pvx-share.png: the 2002 "pens / amp / livox" triangle
      (drawn over a posterized photo) beside a big "PVX".
  stencil -> pvx-share-stencil.png: "PVX" over the 2003 "PENSAMPLIVOX RECORDS"
      stencil wordmark.
The originals are tiny (202x144 and 459x34), so they are scaled up here.
Usage: python3 scripts/make-pvx-share.py [triangle|stencil|all]
Needs Pillow and numpy.
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOGOS = os.path.join(ROOT, "images", "pvx", "logos")
STENCIL = os.path.join(LOGOS, "pensamplivox-records-2003.gif")
TRIANGLE = os.path.join(LOGOS, "pens-amp-livox-triangle-2002.png")
FONT = os.path.join(ROOT, "scripts", "fonts", "Archivo-900.ttf")
OUT = os.path.join(ROOT, "images", "pvx")
W, H = 1200, 630
PAPER, INK, ORANGE = (241, 239, 233), (17, 17, 17), (255, 74, 28)


def font(size):
    return ImageFont.truetype(FONT, size)


def wordmark(width):
    """The stencil logo as a mask (255 = ink), scaled to `width` with crisp edges."""
    g = Image.open(STENCIL).convert("L")
    ink = Image.fromarray(255 - np.asarray(g))
    h = round(ink.height * width / ink.width)
    big = np.asarray(ink.resize((width, h), Image.LANCZOS), dtype=np.float32)
    # Steepen the ramp so the big upscale reads as a sharp print, not a blur.
    big = np.clip((big - 70) * 2.4, 0, 255).astype(np.uint8)
    return Image.fromarray(big)


def stencil():
    im = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(im)
    top = 112  # centres the block vertically
    f = font(250)
    l, t, r, b = d.textbbox((0, 0), "PVX", font=f)
    d.text(((W - (r - l)) / 2 - l, top - t), "PVX", font=f, fill=INK)
    mark = wordmark(1060)
    y = top + (b - t) + 48
    im.paste(Image.new("RGB", mark.size, INK), ((W - mark.width) // 2, y), mark)
    y2 = y + mark.height + 46
    d.rectangle(((W - 120) // 2, y2, (W + 120) // 2, y2 + 8), fill=ORANGE)
    tag = "WICKER PARK, CHICAGO  ·  DISTRIBUTED BY SOME TOTAL"
    l, t, r, b = d.textbbox((0, 0), tag, font=font(30))
    d.text(((W - (r - l)) / 2 - l, y2 + 36 - t), tag, font=font(30), fill=INK)
    return im


def triangle():
    im = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(im)
    art = Image.open(TRIANGLE).convert("RGB")
    art = art.resize((art.width * 3, art.height * 3), Image.LANCZOS)
    x, y = 60, (H - art.height) // 2
    im.paste(art, (x, y))
    tx = x + art.width + 56
    f = font(180)
    l, t, r, b = d.textbbox((0, 0), "PVX", font=f)
    f2 = font(25)
    block = (b - t) + 50 + 8 + 36 + 38 + 19  # PVX, rule, two tagline lines
    ty = (H - block) // 2  # centre the text block beside the art
    d.text((tx - l, ty - t), "PVX", font=f, fill=INK)
    ry = ty + (b - t) + 50
    d.rectangle((tx, ry, tx + 120, ry + 8), fill=ORANGE)
    for i, line in enumerate(("WICKER PARK, CHICAGO", "DISTRIBUTED BY SOME TOTAL")):
        l, t, r, b = d.textbbox((0, 0), line, font=f2)
        d.text((tx - l, ry + 36 + i * 38 - t), line, font=f2, fill=INK)
    return im


def main():
    which = sys.argv[1] if len(sys.argv) > 1 else "triangle"
    jobs = {"triangle": (triangle, "pvx-share.png"), "stencil": (stencil, "pvx-share-stencil.png")}
    for name in jobs if which == "all" else [which]:
        make, out = jobs[name]
        path = os.path.join(OUT, out)
        make().save(path)
        print(path)


if __name__ == "__main__":
    main()
