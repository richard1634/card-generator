#!/usr/bin/env python3
"""Blank blurry text on the best AI-polished card and restamp crisp card text."""

from __future__ import annotations

import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont


ROOT = Path(__file__).resolve().parent
OUT = ROOT / "final_cards"

SOURCE = ROOT / "ai_overlay_sharpened" / "composite_sharpened_01.jpg"
FALLBACK = ROOT / "final_cards" / "irelia_ai_overlay_attempt_05_composite.png"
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


def font(path: Path, size: int) -> ImageFont.FreeTypeFont:
    if path.exists():
        return ImageFont.truetype(str(path), size)
    return ImageFont.truetype(r"C:\Windows\Fonts\arial.ttf", size)


def cover_resize(image: Image.Image, size: tuple[int, int]) -> Image.Image:
    sw, sh = image.size
    dw, dh = size
    scale = max(dw / sw, dh / sh)
    nw, nh = math.ceil(sw * scale), math.ceil(sh * scale)
    resized = image.resize((nw, nh), Image.Resampling.LANCZOS)
    left = (nw - dw) // 2
    top = (nh - dh) // 2
    return resized.crop((left, top, left + dw, top + dh))


def sxy(size: tuple[int, int], x: float, y: float) -> tuple[int, int]:
    w, h = size
    return round(x * w / 745), round(y * h / 1040)


def sbox(size: tuple[int, int], box: tuple[float, float, float, float]) -> tuple[int, int, int, int]:
    x1, y1 = sxy(size, box[0], box[1])
    x2, y2 = sxy(size, box[2], box[3])
    return x1, y1, x2, y2


def fit_font(path: Path, text: str, max_w: int, start: int) -> ImageFont.FreeTypeFont:
    size = start
    probe = Image.new("RGB", (10, 10))
    draw = ImageDraw.Draw(probe)
    while size > 5:
        f = font(path, size)
        box = draw.textbbox((0, 0), text, font=f)
        if box[2] - box[0] <= max_w:
            return f
        size -= 1
    return font(path, size)


def text(draw: ImageDraw.ImageDraw, xy, value, fnt, fill=WHITE, anchor=None, stroke=0):
    draw.text(xy, value, font=fnt, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=(0, 0, 0, 170))


def sample_fill(im: Image.Image, box: tuple[int, int, int, int], blur=7) -> Image.Image:
    crop = im.crop(box).filter(ImageFilter.GaussianBlur(blur))
    return crop


def icon_crop(ref: Image.Image, box: tuple[int, int, int, int], size: tuple[int, int]) -> Image.Image:
    icon = ref.crop(box).convert("RGBA")
    pix = icon.load()
    for y in range(icon.height):
        for x in range(icon.width):
            r, g, b, a = pix[x, y]
            keep = max(r, g, b) > 105 and (abs(r - g) > 18 or abs(g - b) > 18 or max(r, g, b) > 210)
            pix[x, y] = (r, g, b, 255 if keep else 0)
    return icon.resize(size, Image.Resampling.LANCZOS).filter(ImageFilter.UnsharpMask(radius=0.6, percent=170, threshold=2))


def draw_shield(draw: ImageDraw.ImageDraw, x: int, y: int, scale: float):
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


def main() -> int:
    OUT.mkdir(exist_ok=True)
    src_path = SOURCE if SOURCE.exists() else FALLBACK
    im = Image.open(src_path).convert("RGBA")
    # Normalize to the official-ish 864x1207 working size used by the AI attempts.
    im = cover_resize(im, (864, 1207))
    size = im.size
    w, h = size
    sx = w / 745
    sy = h / 1040
    sc = (sx + sy) / 2

    cleaned = im.copy()
    draw = ImageDraw.Draw(cleaned)

    # Blank fuzzy AI text/number regions while preserving the AI-polished frame.
    for box in [
        (57, 52, 118, 119),     # cost number
        (603, 49, 688, 128),    # might number
        (75, 545, 415, 576),    # type line
        (77, 590, 378, 661),    # name/subtitle
        (70, 704, 690, 855),    # rules text
        (72, 891, 610, 943),    # flavor
        (28, 994, 710, 1030),   # footer
    ]:
        b = sbox(size, box)
        cleaned.paste(sample_fill(cleaned, b, blur=12), b)

    # Reinforce official-ish blank plates where sampling cannot remove text cleanly.
    draw.ellipse(sbox(size, (57, 54, 116, 117)), fill=(25, 21, 53, 230))
    draw.rectangle(sbox(size, (77, 548, 418, 575)), fill=(12, 11, 20, 225))
    draw.polygon([sxy(size, 77, 590), sxy(size, 390, 590), sxy(size, 368, 663), sxy(size, 77, 663)], fill=(58, 145, 45, 245))
    draw.rectangle(sbox(size, (68, 704, 695, 858)), fill=(19, 17, 31, 128))
    draw.rectangle(sbox(size, (74, 890, 613, 944)), fill=(16, 16, 22, 148))

    # Fonts.
    number = font(ARIAL_BOLD, round(55 * sc))
    type_f = fit_font(BEBAS, "CHAMPION UNIT  IRELIA  IONIA", round(300 * sx), round(22 * sc))
    name_f = font(GEORGIA_BOLD, round(43 * sc))
    sub_f = font(BEBAS, round(26 * sc))
    keyword_f = font(BEBAS, round(28 * sc))
    body_f = font(GALDER, round(30 * sc))
    body_small = font(GALDER, round(28 * sc))
    footer_f = font(HACK, round(13 * sc))

    # Restamp exact text.
    text(draw, sxy(size, 86, 84), "5", number, anchor="mm", stroke=1)
    text(draw, sxy(size, 644, 84), "4", number, fill=GOLD, anchor="mm")

    text(draw, sxy(size, 83, 548), "CHAMPION UNIT", type_f, fill=GOLD, stroke=1)
    for cx in [199, 275]:
        x, y = sxy(size, cx, 561)
        r = max(4, round(4 * sc))
        draw.polygon([(x, y - r), (x + r, y), (x, y + r), (x - r, y)], fill=GOLD)
    text(draw, sxy(size, 214, 548), "IRELIA", type_f, fill=GOLD, stroke=1)
    text(draw, sxy(size, 290, 548), "IONIA", type_f, fill=GOLD, stroke=1)

    text(draw, sxy(size, 83, 603), "Irelia", name_f, fill=WHITE, stroke=1)
    text(draw, sxy(size, 84, 643), "FERVENT", sub_f, fill=WHITE, stroke=1)

    kx, ky = sxy(size, 82, 714)
    kw, kh = round(98 * sx), round(31 * sy)
    draw.polygon([(kx, ky), (kx + kw, ky), (kx + kw - round(9 * sx), ky + kh), (kx - round(7 * sx), ky + kh)], fill=LIME)
    text(draw, (kx + round(7 * sx), ky - round(3 * sy)), "DEFLECT", keyword_f, fill=(27, 36, 33, 255))

    ref = Image.open(REF).convert("RGBA").resize((745, 1040), Image.Resampling.LANCZOS)
    rune_size = (round(24 * sx), round(25 * sy))
    rune = icon_crop(ref, (424, 708, 449, 733), rune_size)

    text(draw, sxy(size, 188, 704), "(Opponents must pay", body_f, fill=WHITE, stroke=1)
    cleaned.alpha_composite(rune, sxy(size, 417, 707))
    text(draw, sxy(size, 454, 704), "to choose me", body_f, fill=WHITE, stroke=1)
    text(draw, sxy(size, 82, 738), "with a spell or ability.)", body_f, fill=WHITE, stroke=1)
    text(draw, sxy(size, 82, 790), "When you choose or ready me, give me +1", body_f, fill=WHITE, stroke=1)
    draw_shield(draw, *sxy(size, 550, 786), scale=sc)
    text(draw, sxy(size, 82, 830), "this turn.", body_f, fill=WHITE, stroke=1)
    text(draw, sxy(size, 86, 907), '"Everyone has a purpose."', body_small, fill=(236, 235, 226, 255), stroke=1)

    text(draw, sxy(size, 36, 1005), "SFD  -  225*/221", footer_f, fill=WHITE)
    text(draw, sxy(size, 532, 1005), "/ Bo Chen  -  (c)2025 RGI", footer_f, fill=WHITE)

    out = OUT / "irelia_ai_polished_restamped_text.png"
    out2 = OUT / "irelia_ai_polished_restamped_text_2x.png"
    cleaned.convert("RGB").save(out, quality=96)
    cleaned.resize((w * 2, h * 2), Image.Resampling.LANCZOS).convert("RGB").save(out2, quality=96)
    print(out)
    print(out2)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
