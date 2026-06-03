#!/usr/bin/env python3
"""Merge AI white-matte and black-matte overlay extractions into one overlay."""

from __future__ import annotations

import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont


ROOT = Path(__file__).resolve().parent
OUT = ROOT / "final_cards"
WHITE_SRC = ROOT / "ai_overlay_bw" / "overlay_white_01.jpg"
BLACK_SRC = ROOT / "ai_overlay_bw" / "overlay_black_portrait_01.jpg"
ART = Path(r"C:\Users\leric\Downloads\irel1.jpg")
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
SIZE = (864, 1207)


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
    return round(x * size[0] / 745), round(y * size[1] / 1040)


def b(size, x1, y1, x2, y2):
    return (*p(size, x1, y1), *p(size, x2, y2))


def key_white(src: Image.Image) -> Image.Image:
    src = cover_resize(src.convert("RGBA"), SIZE)
    out = Image.new("RGBA", SIZE, (0, 0, 0, 0))
    sp, op = src.load(), out.load()
    for y in range(SIZE[1]):
        for x in range(SIZE[0]):
            r, g, bb, _ = sp[x, y]
            mx, mn = max(r, g, bb), min(r, g, bb)
            sat = mx - mn
            # White matte disappears. Saturated or dark pixels are overlay.
            if mx > 236 and sat < 22:
                a = 0
            elif sat < 18 and 150 < mx < 236:
                a = 0
            elif sat < 18 and 85 < mx < 150:
                a = 45
            else:
                a = 255
            op[x, y] = (r, g, bb, a)
    return out.filter(ImageFilter.UnsharpMask(radius=0.5, percent=120, threshold=2))


def key_black(src: Image.Image) -> Image.Image:
    src = cover_resize(src.convert("RGBA"), SIZE)
    out = Image.new("RGBA", SIZE, (0, 0, 0, 0))
    sp, op = src.load(), out.load()
    for y in range(SIZE[1]):
        for x in range(SIZE[0]):
            r, g, bb, _ = sp[x, y]
            mx, mn = max(r, g, bb), min(r, g, bb)
            sat = mx - mn
            # Pure/near black matte disappears. Keep light text/gold/green,
            # but do not trust black pass for dark panels.
            if mx < 24:
                a = 0
            elif mx < 65 and sat < 22:
                a = 0
            elif mx < 95 and sat < 16:
                a = 35
            else:
                a = 255
            op[x, y] = (r, g, bb, a)
    return out.filter(ImageFilter.UnsharpMask(radius=0.5, percent=120, threshold=2))


def merge_overlays(white: Image.Image, black: Image.Image) -> Image.Image:
    w = white.convert("RGBA")
    k = black.convert("RGBA")
    out = Image.new("RGBA", SIZE, (0, 0, 0, 0))
    wp, kp, op = w.load(), k.load(), out.load()
    for y in range(SIZE[1]):
        for x in range(SIZE[0]):
            wr, wg, wb, wa = wp[x, y]
            kr, kg, kb, ka = kp[x, y]
            # Prefer black pass for bright/white text and small light icons,
            # white pass for dark panels and saturated green/gold UI.
            b_bright = max(kr, kg, kb)
            w_dark = max(wr, wg, wb) < 95 and wa > 0
            if ka > 0 and b_bright > 185:
                op[x, y] = (kr, kg, kb, ka)
            elif wa > 0 and w_dark:
                op[x, y] = (wr, wg, wb, wa)
            elif wa >= ka:
                op[x, y] = (wr, wg, wb, wa)
            else:
                op[x, y] = (kr, kg, kb, ka)

    # Remove common pale-gray matte remnants outside legitimate panels.
    protected = [
        b(SIZE, 72, 704, 696, 858),
        b(SIZE, 72, 890, 614, 944),
        b(SIZE, 20, 990, 720, 1032),
    ]
    op = out.load()
    for y in range(SIZE[1]):
        for x in range(SIZE[0]):
            r, g, bb, a = op[x, y]
            if a == 0:
                continue
            inside = any(x1 <= x <= x2 and y1 <= y <= y2 for x1, y1, x2, y2 in protected)
            mx, mn = max(r, g, bb), min(r, g, bb)
            if not inside and mx - mn < 18 and 80 < mx < 230:
                op[x, y] = (r, g, bb, 0)
    return out


def text(draw, pos, value, fnt, fill=WHITE, anchor=None, stroke=0):
    draw.text(pos, value, font=fnt, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=(0, 0, 0, 175))


def icon_crop(ref: Image.Image, crop_box, target_size):
    icon = ref.crop(crop_box).convert("RGBA")
    pix = icon.load()
    for y in range(icon.height):
        for x in range(icon.width):
            r, g, bb, a = pix[x, y]
            keep = max(r, g, bb) > 105 and (abs(r - g) > 18 or abs(g - bb) > 18 or max(r, g, bb) > 210)
            pix[x, y] = (r, g, bb, 255 if keep else 0)
    return icon.resize(target_size, Image.Resampling.LANCZOS)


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


def restamp(card: Image.Image) -> Image.Image:
    size = card.size
    sx, sy = size[0] / 745, size[1] / 1040
    sc = (sx + sy) / 2
    draw = ImageDraw.Draw(card)

    # Clean text surfaces before exact restamp.
    draw.ellipse(b(size, 57, 54, 116, 117), fill=(28, 24, 58, 238))
    draw.rectangle(b(size, 614, 58, 682, 121), fill=(184, 146, 50, 150))
    draw.rectangle(b(size, 77, 548, 418, 575), fill=(12, 11, 20, 236))
    draw.polygon([p(size, 77, 590), p(size, 397, 590), p(size, 374, 664), p(size, 77, 664)], fill=(60, 151, 45, 248))
    draw.rectangle(b(size, 72, 704, 696, 858), fill=(18, 16, 32, 160))
    draw.rectangle(b(size, 72, 890, 614, 944), fill=(16, 16, 22, 158))
    draw.rectangle(b(size, 26, 993, 714, 1030), fill=(25, 20, 28, 90))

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
    card.alpha_composite(rune, p(size, 417, 707))
    text(draw, p(size, 454, 704), "to choose me", body_f, fill=WHITE, stroke=1)
    text(draw, p(size, 82, 738), "with a spell or ability.)", body_f, fill=WHITE, stroke=1)
    text(draw, p(size, 82, 790), "When you choose or ready me, give me +1", body_f, fill=WHITE, stroke=1)
    draw_shield(draw, *p(size, 550, 786), scale=sc)
    text(draw, p(size, 82, 830), "this turn.", body_f, fill=WHITE, stroke=1)
    text(draw, p(size, 86, 907), '"Everyone has a purpose."', body_small, fill=(236, 235, 226, 255), stroke=1)
    text(draw, p(size, 36, 1005), "SFD  -  225*/221", footer_f, fill=WHITE)
    text(draw, p(size, 532, 1005), "/ Bo Chen  -  (c)2025 RGI", footer_f, fill=WHITE)
    return card


def main() -> int:
    OUT.mkdir(exist_ok=True)
    white = key_white(Image.open(WHITE_SRC))
    black = key_black(Image.open(BLACK_SRC))
    merged = merge_overlays(white, black)
    white.save(OUT / "irelia_white_matte_keyed_only.png")
    black.save(OUT / "irelia_black_matte_keyed_only.png")
    merged.save(OUT / "irelia_bw_merged_overlay.png")
    art = cover_resize(Image.open(ART).convert("RGBA"), SIZE)
    composite = Image.alpha_composite(art, merged)
    composite = restamp(composite)
    composite.convert("RGB").save(OUT / "irelia_bw_merged_overlay_restamped_card.png", quality=96)
    composite.resize((SIZE[0] * 2, SIZE[1] * 2), Image.Resampling.LANCZOS).convert("RGB").save(
        OUT / "irelia_bw_merged_overlay_restamped_card_2x.png", quality=96
    )
    print(OUT / "irelia_bw_merged_overlay.png")
    print(OUT / "irelia_bw_merged_overlay_restamped_card.png")
    print(OUT / "irelia_bw_merged_overlay_restamped_card_2x.png")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
