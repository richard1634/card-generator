#!/usr/bin/env python3
"""Stamp sharp text onto the best textless AI-transferred card."""

from __future__ import annotations

import math
import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont


ROOT = Path(__file__).resolve().parent
OUT = ROOT / "final_cards"
DEFAULT_SOURCE = ROOT / "ai_textless_transfer" / "textless_transfer_02_01.jpg"
REF = ROOT / "reference_irelia_fervent_card.webp"

FONTS = ROOT / "maker_fonts"
BEBAS = FONTS / "0f58fb07ab5ab6ae-s.p.ttf"
GALDER = FONTS / "c153a59176b32890-s.p.ttf"
HACK = FONTS / "3c13bf98480b8e31-s.p.ttf"
GEORGIA_BOLD = Path(r"C:\Windows\Fonts\georgiab.ttf")
ARIAL_BOLD = Path(r"C:\Windows\Fonts\arialbd.ttf")

WHITE = (250, 248, 238, 255)
GOLD = (220, 180, 56, 255)
LIME = (184, 213, 50, 255)


def font(path: Path, size: int):
    return ImageFont.truetype(str(path if path.exists() else Path(r"C:\Windows\Fonts\arial.ttf")), size)


def cover_resize(image: Image.Image, size: tuple[int, int]) -> Image.Image:
    sw, sh = image.size
    dw, dh = size
    scale = max(dw / sw, dh / sh)
    nw, nh = math.ceil(sw * scale), math.ceil(sh * scale)
    resized = image.resize((nw, nh), Image.Resampling.LANCZOS)
    left = (nw - dw) // 2
    top = (nh - dh) // 2
    return resized.crop((left, top, left + dw, top + dh))


def p(size, x, y):
    w, h = size
    return round(x * w / 745), round(y * h / 1040)


def b(size, x1, y1, x2, y2):
    return (*p(size, x1, y1), *p(size, x2, y2))


def text(draw, pos, value, fnt, fill=WHITE, anchor=None, stroke=0):
    draw.text(pos, value, font=fnt, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=(0, 0, 0, 175))


def icon_crop(ref: Image.Image, box: tuple[int, int, int, int], size: tuple[int, int]) -> Image.Image:
    icon = ref.crop(box).convert("RGBA")
    pix = icon.load()
    for y in range(icon.height):
        for x in range(icon.width):
            r, g, bb, a = pix[x, y]
            keep = max(r, g, bb) > 105 and (abs(r - g) > 18 or abs(g - bb) > 18 or max(r, g, bb) > 210)
            pix[x, y] = (r, g, bb, 255 if keep else 0)
    return icon.resize(size, Image.Resampling.LANCZOS).filter(ImageFilter.UnsharpMask(radius=0.6, percent=170, threshold=2))


def draw_shield(draw, x, y, scale):
    pts = [
        (x + 12 * scale, y),
        (x + 23 * scale, y + 4 * scale),
        (x + 23 * scale, y + 18 * scale),
        (x + 17 * scale, y + 27 * scale),
        (x + 12 * scale, y + 31 * scale),
        (x + 7 * scale, y + 27 * scale),
        (x + 1 * scale, y + 18 * scale),
        (x + 1 * scale, y + 4 * scale),
    ]
    pts = [(round(px), round(py)) for px, py in pts]
    width = max(2, round(2 * scale))
    draw.line(pts + [pts[0]], fill=WHITE, width=width, joint="curve")
    draw.line((round(x + 12 * scale), round(y + 7 * scale), round(x + 12 * scale), round(y + 24 * scale)), fill=WHITE, width=width)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", default=str(DEFAULT_SOURCE))
    parser.add_argument("--name", default="irelia_ai_textless_transfer_restamped")
    args = parser.parse_args()
    OUT.mkdir(exist_ok=True)
    im = Image.open(args.source).convert("RGBA")
    im = cover_resize(im, (864, 1207))
    size = im.size
    sx, sy = size[0] / 745, size[1] / 1040
    sc = (sx + sy) / 2
    draw = ImageDraw.Draw(im)

    # Subtle dark reinforcement only behind text, preserving the AI geometry.
    draw.rectangle(b(size, 74, 704, 696, 858), fill=(16, 14, 28, 72))
    draw.rectangle(b(size, 74, 890, 614, 944), fill=(12, 12, 18, 98))

    number = font(ARIAL_BOLD, round(54 * sc))
    type_f = font(BEBAS, round(22 * sc))
    name_f = font(GEORGIA_BOLD, round(42 * sc))
    sub_f = font(BEBAS, round(26 * sc))
    keyword_f = font(BEBAS, round(28 * sc))
    body_f = font(GALDER, round(30 * sc))
    body_small = font(GALDER, round(28 * sc))
    footer_f = font(HACK, round(13 * sc))

    text(draw, p(size, 86, 84), "5", number, fill=WHITE, anchor="mm", stroke=1)
    text(draw, p(size, 644, 84), "4", number, fill=GOLD, anchor="mm")

    text(draw, p(size, 83, 548), "CHAMPION UNIT", type_f, fill=GOLD, stroke=1)
    for cx in [199, 275]:
        x, y = p(size, cx, 561)
        r = max(4, round(4 * sc))
        draw.polygon([(x, y - r), (x + r, y), (x, y + r), (x - r, y)], fill=GOLD)
    text(draw, p(size, 214, 548), "IRELIA", type_f, fill=GOLD, stroke=1)
    text(draw, p(size, 290, 548), "IONIA", type_f, fill=GOLD, stroke=1)

    text(draw, p(size, 83, 603), "Irelia", name_f, fill=WHITE, stroke=1)
    text(draw, p(size, 84, 643), "FERVENT", sub_f, fill=WHITE, stroke=1)

    kx, ky = p(size, 82, 714)
    kw, kh = round(98 * sx), round(31 * sy)
    draw.polygon([(kx, ky), (kx + kw, ky), (kx + kw - round(9 * sx), ky + kh), (kx - round(7 * sx), ky + kh)], fill=LIME)
    text(draw, (kx + round(7 * sx), ky - round(3 * sy)), "DEFLECT", keyword_f, fill=(27, 36, 33, 255))

    ref = Image.open(REF).convert("RGBA").resize((745, 1040), Image.Resampling.LANCZOS)
    rune = icon_crop(ref, (424, 708, 449, 733), (round(24 * sx), round(25 * sy)))
    text(draw, p(size, 188, 704), "(Opponents must pay", body_f, fill=WHITE, stroke=1)
    im.alpha_composite(rune, p(size, 417, 707))
    text(draw, p(size, 454, 704), "to choose me", body_f, fill=WHITE, stroke=1)
    text(draw, p(size, 82, 738), "with a spell or ability.)", body_f, fill=WHITE, stroke=1)
    text(draw, p(size, 82, 790), "When you choose or ready me, give me +1", body_f, fill=WHITE, stroke=1)
    draw_shield(draw, *p(size, 550, 786), scale=sc)
    text(draw, p(size, 82, 830), "this turn.", body_f, fill=WHITE, stroke=1)
    text(draw, p(size, 86, 907), '"Everyone has a purpose."', body_small, fill=(236, 235, 226, 255), stroke=1)

    text(draw, p(size, 36, 1005), "SFD  -  225*/221", footer_f, fill=WHITE)
    text(draw, p(size, 532, 1005), "/ Bo Chen  -  (c)2025 RGI", footer_f, fill=WHITE)

    out = OUT / f"{args.name}.png"
    out2 = OUT / f"{args.name}_2x.png"
    im.convert("RGB").save(out, quality=96)
    im.resize((size[0] * 2, size[1] * 2), Image.Resampling.LANCZOS).convert("RGB").save(out2, quality=96)
    print(out)
    print(out2)


if __name__ == "__main__":
    main()
