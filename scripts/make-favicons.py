#!/usr/bin/env python3
"""Make the site icons from the "S" and "T" of the Some Total logo.

Usage: python3 scripts/make-favicons.py [style]
  style: plain (default; "ST" and "SOME TOTAL" in extra-bold Archivo,
         orange on black), ember (the logo's ST, orange
         on black), orange, paper or black

Writes favicon.ico and favicon-32.png (browser tabs) and apple-touch-icon.png,
icon-192.png and icon-512.png (phones, iMessage; "SOME TOTAL" in the plain style) to the repo root, and
images/some-total-share.png, the default link-preview image (the phone
icon at 1200px).
Needs Pillow and numpy (pip install pillow numpy).
"""
import os
import sys

import numpy as np
from PIL import Image, ImageFilter, ImageOps

STYLES = {  # background, letters
    "ember": ("#111111", "#ff4a1c"),
    "orange": ("#ff4a1c", "#111111"),
    "paper": ("#f1efe9", "#111111"),
    "black": ("#111111", "#f1efe9"),
}

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# Archivo at weight 900, the site's display font (SIL Open Font License).
FONT = os.path.join(ROOT, "scripts", "fonts", "Archivo-900.ttf")
LOGO = os.path.join(ROOT, "images", "some-total-400sq.jpg")
# Where the S of SOME and the T of TOTAL sit in the 400px logo.
S_BOX = (46, 104, 117, 197)
T_BOX = (26, 197, 106, 297)


def static(w, h, grain=2, lo=110, hi=245, seed=7):
    """Grey TV static: random grain, smeared a little sideways, with row flicker."""
    rng = np.random.default_rng(seed)
    n = rng.random((h // grain + 1, w // grain + 1))
    n = 0.6 * n + 0.4 * np.roll(n, 1, axis=1)
    n = np.clip(n + rng.normal(0, 0.08, (n.shape[0], 1)), 0, 1)
    return Image.fromarray((lo + (hi - lo) * n).astype("uint8"), "L").resize((w, h), Image.NEAREST).convert("RGB")


def ink_mask():
    src = Image.open(LOGO).convert("L")
    # Drop the cloud texture: dark ink stays, light grey goes to white.
    return ImageOps.invert(src.point(lambda v: 0 if v < 40 else 255 if v > 150 else int((v - 40) * 255 / 110)))


def sharpen_up(m, width):
    """Upscale a mask, then re-sharpen the edges the logo's 400px size leaves soft."""
    sc = width / m.width
    m = m.resize((width, round(m.height * sc)), Image.LANCZOS).filter(ImageFilter.GaussianBlur(max(1, sc * 0.7)))
    return m.point(lambda v: max(0, min(255, (v - 128) * 6 + 128)))


def paste_center(bg, mask, color="#111111"):
    bg.paste(Image.new("RGB", mask.size, color), ((bg.width - mask.width) // 2, (bg.height - mask.height) // 2), mask)
    return bg


def letters():
    """The S and T side by side, as a mask (white = ink), at 1024px wide."""
    ink = ink_mask()

    def glyph(box):
        g = ink.crop(box)
        return g.crop(g.point(lambda v: 255 if v > 60 else 0).getbbox())

    s, t = glyph(S_BOX), glyph(T_BOX)
    gap, h = 6, max(s.height, t.height)
    m = Image.new("L", (s.width + gap + t.width, h), 0)
    m.paste(s, (0, (h - s.height) // 2))
    m.paste(t, (s.width + gap, (h - t.height) // 2))
    return sharpen_up(m, 1024)


def tile(mask, size, bg, fg, pad=0.12):
    """bg "static" means TV static (grain sized for a phone icon)."""
    w = 1024
    inner = int(w * (1 - 2 * pad))
    sc = inner / max(mask.size)
    m = mask.resize((round(mask.width * sc), round(mask.height * sc)), Image.LANCZOS)
    img = static(w, w, grain=6) if bg == "static" else Image.new("RGB", (w, w), bg)
    return paste_center(img, m, fg).resize((size, size), Image.LANCZOS)


def plain(size, margin=0.08, stretch=1.2, bold=0.012):
    """Tab icon: "ST" drawn the same way as the SOME TOTAL phone icon (extra-bold
    Archivo, a little taller than normal, orange on black), filling the square."""
    from PIL import ImageDraw, ImageFont
    px = 800
    font = ImageFont.truetype(FONT, px)
    bb = font.getbbox("ST")
    m = Image.new("L", (bb[2] + 100, bb[3] + 100), 0)
    ImageDraw.Draw(m).text((50, 50), "ST", font=font, fill=255)
    m = m.filter(ImageFilter.MaxFilter(2 * round(px * bold) + 1))
    m = m.crop(m.getbbox())
    w = 1024
    inner = w * (1 - 2 * margin)
    sc = min(inner / m.width, inner / (m.height * stretch))
    m = m.resize((round(m.width * sc), round(m.height * sc * stretch)), Image.LANCZOS)
    img = Image.new("RGB", (w, w), "#111111")
    return paste_center(img, m, "#ff4a1c").resize((size, size), Image.LANCZOS)


def stacked(size, margin=0.08, gap=0.05, stretch=1.2, bold=0.012):
    """Phone icon: SOME over TOTAL, justified. Both words are the same height
    and width: SOME, the shorter word, is stretched wider to match TOTAL.
    `stretch` makes the letters that much taller than normal; `bold` thickens
    the strokes past the font's heaviest weight (as a share of the type size)."""
    from PIL import ImageDraw, ImageFont
    px = 800
    font = ImageFont.truetype(FONT, px)
    grow = 2 * round(px * bold) + 1  # square dilation keeps the corners sharp

    def word(t):
        bb = font.getbbox(t)
        m = Image.new("L", (bb[2] + 100, bb[3] + 100), 0)
        ImageDraw.Draw(m).text((50, 50), t, font=font, fill=255)
        return m.filter(ImageFilter.MaxFilter(grow)).crop(m.filter(ImageFilter.MaxFilter(grow)).getbbox())

    w = 1024
    inner, g = w * (1 - 2 * margin), w * gap
    some, total = word("SOME"), word("TOTAL")
    h = round(total.height * inner / total.width * stretch)
    words = [x.resize((round(inner), h), Image.LANCZOS) for x in (some, total)]
    img = Image.new("RGB", (w, w), "#111111")
    y = (w - 2 * h - g) / 2
    for x in words:
        img.paste(Image.new("RGB", x.size, "#ff4a1c"), (round((w - x.width) / 2), round(y)), x)
        y += h + g
    return img.resize((size, size), Image.LANCZOS)


def main():
    style = sys.argv[1] if len(sys.argv) > 1 else "plain"
    mask = letters()
    if style == "plain":
        small = plain
    else:
        bg, fg = STYLES[style]
        small = lambda size: tile(mask, size, bg, fg)
    small(256).save(os.path.join(ROOT, "favicon.ico"), sizes=[(16, 16), (32, 32), (48, 48)])
    small(32).save(os.path.join(ROOT, "favicon-32.png"))
    big = stacked if style == "plain" else small
    big(180).save(os.path.join(ROOT, "apple-touch-icon.png"))
    big(192).save(os.path.join(ROOT, "icon-192.png"))
    big(512).save(os.path.join(ROOT, "icon-512.png"))
    stacked(1200).save(os.path.join(ROOT, "images", "some-total-share.png"))
    print(f"Made the {style} icons.")


if __name__ == "__main__":
    main()
