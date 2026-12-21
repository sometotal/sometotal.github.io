#!/usr/bin/env python3
"""Make the PVX link-preview image, images/pvx/pvx-share.png.

Uses the "PENSAMPLIVOX RECORDS" stencil wordmark from the 2003 pensamplivox.com
header (images/pvx/logos/pensamplivox-records-2003.gif, saved from the Web
Archive). The original is only 459x34, so it is scaled up and its edges
re-sharpened; the stencil's rough edges hide the softness.
Usage: python3 scripts/make-pvx-share.py   (needs Pillow and numpy)
"""
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOGO = os.path.join(ROOT, "images", "pvx", "logos", "pensamplivox-records-2003.gif")
FONT = os.path.join(ROOT, "scripts", "fonts", "Archivo-900.ttf")
OUT = os.path.join(ROOT, "images", "pvx", "pvx-share.png")
W, H = 1200, 630
TOP = 112  # centres the block vertically
PAPER, INK, ORANGE = (241, 239, 233), (17, 17, 17), (255, 74, 28)


def wordmark(width):
    """The stencil logo as a mask (255 = ink), scaled to `width` with crisp edges."""
    g = Image.open(LOGO).convert("L")
    ink = Image.fromarray(255 - np.asarray(g))
    h = round(ink.height * width / ink.width)
    big = np.asarray(ink.resize((width, h), Image.LANCZOS), dtype=np.float32)
    # Steepen the ramp so the 14x upscale reads as a sharp print, not a blur.
    big = np.clip((big - 70) * 2.4, 0, 255).astype(np.uint8)
    return Image.fromarray(big)


def main():
    im = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(im)
    # "PVX" in the house display face, big, above the old wordmark.
    f = ImageFont.truetype(FONT, 250)
    l, t, r, b = d.textbbox((0, 0), "PVX", font=f)
    d.text(((W - (r - l)) / 2 - l, TOP - t), "PVX", font=f, fill=INK)
    mark = wordmark(1060)
    y = TOP + (b - t) + 48
    im.paste(Image.new("RGB", mark.size, INK), ((W - mark.width) // 2, y), mark)
    # Orange rule and tagline.
    y2 = y + mark.height + 46
    d.rectangle(((W - 120) // 2, y2, (W + 120) // 2, y2 + 8), fill=ORANGE)
    f2 = ImageFont.truetype(FONT, 30)
    tag = "WICKER PARK, CHICAGO  ·  DISTRIBUTED BY SOME TOTAL"
    l, t, r, b = d.textbbox((0, 0), tag, font=f2)
    d.text(((W - (r - l)) / 2 - l, y2 + 36 - t), tag, font=f2, fill=INK)
    im.save(OUT)
    print(OUT)


if __name__ == "__main__":
    main()
