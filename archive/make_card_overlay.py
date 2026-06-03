#!/usr/bin/env python3
"""Render a Riftbound-like custom card overlay over clean artwork."""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont


CANVAS = (1792, 2400)
GOLD = (218, 181, 63, 255)
GOLD_DARK = (149, 116, 37, 255)
WHITE = (255, 255, 245, 255)
GREEN = (70, 153, 50, 245)
LIME = (190, 220, 58, 255)
DARK = (16, 11, 31, 218)
DEEP_PURPLE = (28, 12, 67, 205)


FONT_DIR = Path("C:/Windows/Fonts")


def font(name: str, size: int) -> ImageFont.FreeTypeFont:
    path = FONT_DIR / name
    if not path.exists():
        path = FONT_DIR / "arial.ttf"
    return ImageFont.truetype(str(path), size=size)


FONTS = {
    "number": "arialbd.ttf",
    "bold": "arialbd.ttf",
    "regular": "arial.ttf",
    "italic": "ariali.ttf",
    "bold_italic": "arialbi.ttf",
    "condensed": "bahnschrift.ttf",
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Composite card overlays onto generated art.")
    parser.add_argument("--art", default="C:/Users/leric/Downloads/irel1.jpg")
    parser.add_argument("--data", default="card_data_irelia.json")
    parser.add_argument("--out", default="final_cards/irelia_custom_card.png")
    parser.add_argument("--reference", default="C:/Users/leric/Downloads/irel1.jpg")
    return parser.parse_args()


def cover_resize(image: Image.Image, size: tuple[int, int]) -> Image.Image:
    src_w, src_h = image.size
    dst_w, dst_h = size
    scale = max(dst_w / src_w, dst_h / src_h)
    new_size = (math.ceil(src_w * scale), math.ceil(src_h * scale))
    resized = image.resize(new_size, Image.Resampling.LANCZOS)
    left = (new_size[0] - dst_w) // 2
    top = (new_size[1] - dst_h) // 2
    return resized.crop((left, top, left + dst_w, top + dst_h))


def rounded_mask(size: tuple[int, int], radius: int) -> Image.Image:
    mask = Image.new("L", size, 0)
    draw = ImageDraw.Draw(mask)
    draw.rounded_rectangle((0, 0, size[0] - 1, size[1] - 1), radius=radius, fill=255)
    return mask


def line(draw: ImageDraw.ImageDraw, points, fill=GOLD, width=6):
    draw.line(points, fill=fill, width=width, joint="curve")


def polygon(draw: ImageDraw.ImageDraw, points, fill, outline=None, width=1):
    draw.polygon(points, fill=fill)
    if outline:
        draw.line(points + [points[0]], fill=outline, width=width, joint="curve")


def draw_shadowed_text(draw, xy, text, font_obj, fill=WHITE, stroke=2, anchor=None, spacing=4):
    x, y = xy
    draw.multiline_text(
        (x + 3, y + 4),
        text,
        font=font_obj,
        fill=(0, 0, 0, 160),
        spacing=spacing,
        anchor=anchor,
    )
    draw.multiline_text(
        xy,
        text,
        font=font_obj,
        fill=fill,
        stroke_width=stroke,
        stroke_fill=(0, 0, 0, 110),
        spacing=spacing,
        anchor=anchor,
    )


def text_width(draw, text, font_obj) -> int:
    box = draw.textbbox((0, 0), text, font=font_obj)
    return box[2] - box[0]


def wrap_text(draw, text: str, font_obj, max_width: int) -> str:
    paragraphs = text.split("\n")
    wrapped = []
    for para in paragraphs:
        if not para.strip():
            wrapped.append("")
            continue
        words = para.split()
        lines = []
        current = ""
        for word in words:
            trial = word if not current else f"{current} {word}"
            if text_width(draw, trial, font_obj) <= max_width:
                current = trial
            else:
                if current:
                    lines.append(current)
                current = word
        if current:
            lines.append(current)
        wrapped.extend(lines)
    return "\n".join(wrapped)


def draw_top_left_cost(draw: ImageDraw.ImageDraw, data: dict):
    cx, cy = 170, 160
    r = 104
    draw.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(22, 18, 51, 235), outline=GOLD, width=7)
    draw.ellipse((cx - r + 18, cy - r + 18, cx + r - 18, cy + r - 18), outline=GOLD, width=4)
    line(draw, [(35, 65), (120, 65), (120, 42), (715, 42), (715, 62)], width=6)
    line(draw, [(35, 250), (35, 70), (67, 70), (67, 52)], width=5)
    line(draw, [(78, 285), (78, 74), (113, 74)], fill=GOLD_DARK, width=4)
    draw_shadowed_text(draw, (cx, cy + 2), data["cost"], font(FONTS["number"], 116), anchor="mm", stroke=0)


def draw_top_right_stat(draw: ImageDraw.ImageDraw, data: dict):
    x1, y1, x2, y2 = 1320, 62, 1698, 250
    line(draw, [(x1, y1), (x2, y1), (x2, y2 - 32)], width=6)
    line(draw, [(x1 + 44, y1 + 44), (x2 - 72, y1 + 44), (x2 - 72, y2 - 64)], width=4)
    line(draw, [(x1 + 96, y2), (x2, y2), (x2, y2 - 44)], fill=GOLD_DARK, width=4)
    shield = [(1392, 100), (1452, 118), (1452, 183), (1424, 215), (1392, 232), (1360, 215), (1332, 183), (1332, 118)]
    draw.line(shield + [shield[0]], fill=GOLD, width=5, joint="curve")
    draw.line([(1392, 121), (1392, 200)], fill=GOLD, width=5)
    draw.arc((1363, 124, 1421, 182), 40, 140, fill=GOLD, width=4)
    draw_shadowed_text(draw, (1582, 151), data["stat"], font(FONTS["number"], 104), fill=(239, 205, 81, 255), anchor="mm", stroke=0)


def draw_gold_corner_frame(draw: ImageDraw.ImageDraw):
    # Bottom ornament frame
    line(draw, [(78, 1840), (78, 2118), (112, 2118), (112, 2190), (690, 2190), (715, 2218)], width=6)
    line(draw, [(52, 1880), (52, 2132), (84, 2132)], fill=GOLD_DARK, width=4)
    line(draw, [(1685, 1840), (1685, 2118), (1649, 2118), (1649, 2190), (1076, 2190), (1050, 2218)], width=6)
    line(draw, [(1718, 1880), (1718, 2132), (1688, 2132)], fill=GOLD_DARK, width=4)
    line(draw, [(730, 2218), (900, 2218)], width=5)
    line(draw, [(940, 2218), (1040, 2218)], width=5)
    # Small diamonds
    polygon(draw, [(880, 2208), (895, 2193), (910, 2208), (895, 2223)], fill=(244, 210, 41, 255), outline=GOLD_DARK, width=3)
    polygon(draw, [(903, 2208), (918, 2193), (933, 2208), (918, 2223)], fill=(255, 231, 73, 255), outline=GOLD_DARK, width=3)


def draw_type_bar(draw: ImageDraw.ImageDraw, data: dict):
    y = 1278
    polygon(draw, [(0, y), (1075, y), (1138, y + 82), (0, y + 82)], fill=(17, 14, 28, 232), outline=GOLD, width=3)
    draw.ellipse((70, y + 10, 142, y + 82), outline=GOLD, width=5, fill=(35, 37, 55, 235))
    # Simple crest mark
    draw.polygon([(106, y + 24), (132, y + 34), (126, y + 66), (106, y + 74), (86, y + 66), (80, y + 34)], outline=GOLD, fill=None)
    draw.line([(106, y + 34), (106, y + 68)], fill=GOLD, width=4)
    type_font = font(FONTS["condensed"], 43)
    draw_shadowed_text(draw, (166, y + 22), data["type_line"], type_font, fill=(238, 205, 70, 255), stroke=1)


def draw_nameplate(draw: ImageDraw.ImageDraw, data: dict):
    y = 1360
    polygon(draw, [(0, y), (780, y), (885, y + 138), (0, y + 138)], fill=GREEN)
    # black stipple edge approximation
    for i in range(70):
        x = 690 + (i * 17) % 145
        yy = y + 10 + (i * 29) % 120
        alpha = 70 + (i * 23) % 100
        draw.ellipse((x, yy, x + 10, yy + 10), fill=(8, 8, 12, alpha))
    draw_shadowed_text(draw, (118, y + 23), data["name"], font(FONTS["bold"], 78), fill=WHITE, stroke=1)
    draw_shadowed_text(draw, (122, y + 95), data["subtitle"], font(FONTS["bold_italic"], 49), fill=WHITE, stroke=1)


def draw_rules(draw: ImageDraw.ImageDraw, data: dict):
    # Deep lower overlay with soft gradient blocks.
    draw.rectangle((0, 1496, CANVAS[0], 2224), fill=(16, 11, 31, 205))
    draw.rectangle((0, 1768, CANVAS[0], 2224), fill=(35, 14, 80, 190))

    x, y = 175, 1600
    kw_font = font(FONTS["bold_italic"], 45)
    body_font = font(FONTS["regular"], 44)
    keyword = data["keyword"]
    kw_w = text_width(draw, keyword, kw_font) + 30
    polygon(draw, [(x, y + 1), (x + kw_w, y + 1), (x + kw_w - 12, y + 50), (x - 8, y + 50)], fill=LIME)
    draw.text((x + 14, y + 3), keyword, font=kw_font, fill=(22, 33, 36, 255))

    rules = data["rules"]
    first_line, *rest = rules.split("\n")
    first_line = first_line.strip()
    reminder = wrap_text(draw, first_line, body_font, 1120)
    draw_shadowed_text(draw, (x + kw_w + 12, y - 2), reminder, body_font, fill=WHITE, stroke=1, spacing=8)
    reminder_lines = max(1, reminder.count("\n") + 1)
    rest_text = "\n".join(rest).strip()
    if rest_text:
        wrapped = wrap_text(draw, rest_text, body_font, 1235)
        draw_shadowed_text(draw, (x, y + 74 + reminder_lines * 46), wrapped, body_font, fill=WHITE, stroke=1, spacing=8)

    # Flavor strip
    draw.rectangle((150, 2002, 1580, 2122), fill=(18, 18, 30, 145))
    draw_shadowed_text(draw, (202, 2042), f"“{data['flavor']}”", font(FONTS["italic"], 44), fill=(238, 236, 224, 255), stroke=1)


def draw_footer(draw: ImageDraw.ImageDraw, data: dict):
    f = font(FONTS["regular"], 30)
    draw.text((82, 2278), data["collector"], font=f, fill=WHITE)
    draw.text((1172, 2278), f"✎ {data['artist']}  •  {data['copyright']}", font=f, fill=WHITE)
    draw.ellipse((1673, 2256, 1727, 2310), fill=(83, 200, 97, 245), outline=WHITE, width=3)
    draw.ellipse((1690, 2274, 1710, 2294), fill=WHITE)


def apply_card_shape(image: Image.Image) -> Image.Image:
    mask = rounded_mask(CANVAS, 54)
    shaped = Image.new("RGBA", CANVAS, (0, 0, 0, 0))
    shaped.paste(image, (0, 0), mask)
    border = Image.new("RGBA", CANVAS, (0, 0, 0, 0))
    bdraw = ImageDraw.Draw(border)
    bdraw.rounded_rectangle((4, 4, CANVAS[0] - 5, CANVAS[1] - 5), radius=54, outline=(20, 15, 40, 255), width=8)
    return Image.alpha_composite(shaped, border)


def add_foil(canvas: Image.Image) -> Image.Image:
    foil = Image.new("RGBA", CANVAS, (0, 0, 0, 0))
    draw = ImageDraw.Draw(foil)
    streaks = [
        (1220, -60, 1300, 430, (255, 255, 225, 55)),
        (114, 82, 450, 164, (168, 244, 210, 42)),
        (1010, 1030, 1550, 1160, (244, 175, 255, 35)),
        (260, 2120, 650, 2250, (245, 232, 120, 38)),
    ]
    for x1, y1, x2, y2, color in streaks:
        draw.line((x1, y1, x2, y2), fill=color, width=28)
    foil = foil.filter(ImageFilter.GaussianBlur(10))
    return Image.alpha_composite(canvas, foil)


def render_card(art_path: Path, data_path: Path, out_path: Path) -> None:
    data = json.loads(data_path.read_text(encoding="utf-8"))
    art = Image.open(art_path).convert("RGBA")
    art = cover_resize(art, CANVAS)

    # Slightly darken lower half so white rules text reads like the reference.
    vignette = Image.new("RGBA", CANVAS, (0, 0, 0, 0))
    vdraw = ImageDraw.Draw(vignette)
    for i in range(0, 760, 8):
        alpha = int(12 + i / 760 * 112)
        vdraw.rectangle((0, 1260 + i, CANVAS[0], 1268 + i), fill=(16, 10, 42, alpha))
    canvas = Image.alpha_composite(art, vignette)

    overlay = Image.new("RGBA", CANVAS, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    draw_top_left_cost(draw, data)
    draw_top_right_stat(draw, data)
    draw_type_bar(draw, data)
    draw_nameplate(draw, data)
    draw_rules(draw, data)
    draw_gold_corner_frame(draw)
    draw_footer(draw, data)

    combined = Image.alpha_composite(canvas, overlay)
    combined = add_foil(combined)
    combined = apply_card_shape(combined)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    combined.convert("RGB").save(out_path, quality=96)


def main() -> int:
    args = parse_args()
    render_card(Path(args.art), Path(args.data), Path(args.out))
    print(f"Wrote {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
