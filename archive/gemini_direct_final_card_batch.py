#!/usr/bin/env python3
"""Batch direct final-card attempts with strict 5:7 and sharp-text instructions."""

from __future__ import annotations

from pathlib import Path

from google import genai
from PIL import Image, ImageDraw


ROOT = Path(__file__).resolve().parent
SOURCE_ART = Path(r"C:\Users\leric\Downloads\irel3.jpg")
PREPARED_ART = ROOT / "prepared" / "irel3_card_canvas_745x1043.png"
OUT_DIR = ROOT / "ai_direct_final_batch_irel3"
CONTACT_SHEET = ROOT / "final_cards" / "ai_direct_final_batch_irel3_contact.jpg"
CARD_SIZE = (745, 1043)


BASE = """Create a finished custom Riftbound Irelia Fervent card.

Input image 1 is the exact custom artwork to use as the card illustration. Preserve this artwork and extend it under the overlay to the rounded card edges.
Input image 2 is the official Irelia Fervent Riftbound card reference. Match the exact same Irelia Fervent overlay style, layout, widgets, panel positions, frame proportions, and typography hierarchy as closely as possible.

ASPECT RATIO REQUIREMENT:
The final card must be exactly 5:7 aspect ratio, like a standard Pokemon/trading card. Use a normal trading-card canvas, not a tall/narrow phone portrait. Match the official reference card proportions and keep the same broad card silhouette. The output should be 745x1043 pixels or another exact 5:7 equivalent.

Apply the complete official-looking Irelia Fervent card overlay directly onto image 1: gold ornamental border, top-left cost circle, top-right might box with shield icon, black champion type strip, green Irelia nameplate, dark translucent rules area, flavor strip, footer, rarity gem, and bottom-right green icon. The overlay must read as the same Irelia Fervent card design from the reference, not a different custom template.

TEXT SHARPNESS REQUIREMENT:
All text and numbers must be crisp, high-resolution, printed-card sharp, readable at native size, with clean edges. Do not soften, blur, smear, painterly-render, stylize, warp, or approximate the typography. Do not create fake letters or pseudo-text. Treat text like vector typography composited onto the card.

Use this exact readable text:
Top-left cost: 5
Top-right might: 4
Type strip: CHAMPION UNIT • IRELIA • IONIA
Name: Irelia
Subtitle: FERVENT
Rules: DEFLECT (Opponents must pay [rainbow rune icon] to choose me with a spell or ability.) When you choose or ready me, give me +1 [shield icon] this turn.
Flavor: "Everyone has a purpose."
Footer: SFD • 225*/221     Bo Chen     ©2025 RGI

Keep the final card vertical portrait at exact 5:7 aspect ratio. Make it polished, clean, crisp, premium, and official-looking. Do not change the custom character art into the reference art. No extra text, no watermark, no checkerboard."""


VARIANTS = [
    "Prioritize exact 5:7 card geometry, the same Irelia Fervent overlay placement from the reference, and razor-sharp text above all else.",
    "Match the official Irelia Fervent green name banner, top stat widgets, and lower rules panel while keeping the card broad 5:7 and the text perfectly sharp.",
    "Make the result look like a professionally printed physical Irelia Fervent trading card scan, with crisp UI and typography on an exact 5:7 card.",
    "Keep the text simple and clean; avoid decorative text effects, glow, painterly edges, or tall/narrow portrait drift.",
    "Use the official Irelia Fervent reference as a strict layout guide; preserve the custom art but do not invent alternate overlays, alternate card shapes, or replace the artwork.",
]


def cover_resize(image: Image.Image, size: tuple[int, int]) -> Image.Image:
    src_w, src_h = image.size
    dst_w, dst_h = size
    scale = max(dst_w / src_w, dst_h / src_h)
    new_w, new_h = round(src_w * scale), round(src_h * scale)
    resized = image.resize((new_w, new_h), Image.Resampling.LANCZOS)
    left = (new_w - dst_w) // 2
    top = (new_h - dst_h) // 2
    return resized.crop((left, top, left + dst_w, top + dst_h))


def prepare_art() -> Image.Image:
    PREPARED_ART.parent.mkdir(exist_ok=True)
    art = Image.open(SOURCE_ART).convert("RGB")
    prepared = cover_resize(art, CARD_SIZE)
    prepared.save(PREPARED_ART)
    print(PREPARED_ART, prepared.size)
    return prepared


def make_contact_sheet(paths: list[Path]) -> None:
    CONTACT_SHEET.parent.mkdir(exist_ok=True)
    thumb_w, thumb_h = 300, 420
    label_h = 34
    sheet = Image.new("RGB", (thumb_w * 5, thumb_h + label_h), "white")
    draw = ImageDraw.Draw(sheet)
    for i, path in enumerate(paths[:5]):
        im = Image.open(path).convert("RGB")
        im.thumbnail((thumb_w, thumb_h), Image.Resampling.LANCZOS)
        x = i * thumb_w
        sheet.paste(im, (x + (thumb_w - im.width) // 2, label_h + (thumb_h - im.height) // 2))
        draw.text((x + 8, 8), path.stem, fill="black")
    sheet.save(CONTACT_SHEET, quality=95)
    print(CONTACT_SHEET)


def main() -> int:
    OUT_DIR.mkdir(exist_ok=True)
    client = genai.Client(api_key=(ROOT / "api_key.txt").read_text(encoding="utf-8").strip())
    art = prepare_art()
    ref = Image.open(ROOT / "reference_irelia_fervent_card.webp")
    generated_paths: list[Path] = []

    for i, variant in enumerate(VARIANTS, 1):
        prompt = f"{BASE}\n\nAdditional instruction for this variant: {variant}"
        print(f"Generating sharp 5:7 direct batch attempt {i}...")
        response = client.models.generate_content(
            model="gemini-3-pro-image-preview",
            contents=[prompt, art, ref],
        )
        for part_index, part in enumerate(response.parts, 1):
            if part.inline_data:
                mime = part.inline_data.mime_type or "image/jpeg"
                ext = {"image/png": "png", "image/jpeg": "jpg", "image/webp": "webp"}.get(mime, "img")
                path = OUT_DIR / f"irel3_direct_batch_{i:02d}_{part_index:02d}.{ext}"
                path.write_bytes(part.inline_data.data)
                with Image.open(path) as im:
                    print(path, mime, im.size, im.mode)
                generated_paths.append(path)
            elif part.text:
                print(part.text)

    make_contact_sheet(generated_paths)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
