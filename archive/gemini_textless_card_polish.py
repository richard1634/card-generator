#!/usr/bin/env python3
"""Use Gemini to create polished textless Riftbound-style card composites."""

from __future__ import annotations

from pathlib import Path

from google import genai
from PIL import Image


ROOT = Path(__file__).resolve().parent


def read_key(path: Path) -> str:
    key = path.read_text(encoding="utf-8").strip()
    if not key:
        raise RuntimeError(f"Missing API key in {path}")
    return key


PROMPTS = [
    """Create a polished custom Riftbound-style trading card image using the first image as the exact card artwork and the second image as the official visual reference for the Irelia Fervent showcase card UI.

Use the first image as the underlying illustration. Do not replace the character or background with the reference art. Keep the art full-bleed to the rounded card borders.

Apply a clean, official-looking card UI overlay matching the second reference: elegant gold border lines, top-left cost medallion, top-right might box with shield icon area, black/gold champion type strip, green name banner with grunge right edge, translucent dark rules panel, flavor strip, footer ornaments, rarity gem area, bottom-right green icon area.

IMPORTANT: make the card TEXTLESS. Do not render any readable words, letters, numbers, or pseudo-text anywhere. Leave the type strip, name banner, cost circle, might box, rules panel, flavor strip, and footer visually blank/empty so exact text can be added later. Keep icon shapes and decorative UI, but no readable typography.

Output a single finished portrait card image, same proportions as the reference, high polish, crisp UI, no checkerboard, no watermark, no extra border outside the card.""",
    """Make a high quality textless UI pass for a custom Riftbound Irelia card.

Inputs: image 1 is the custom artwork to keep; image 2 is the official Irelia Fervent card to match for overlay style and layout.

Preserve image 1 as the art and extend it beneath the frame to the card edges. Recreate the non-text parts of image 2's overlay as closely as possible: gold frame, top stat widgets, green name plate, black type ribbon, dark translucent rules panel, flavor bar, bottom trim, rarity gem and green footer icon.

No readable text, no numbers, no letters, no fake glyphs. The cost medallion and might box should be blank. The green banner and rules text areas should be clean blank surfaces. The result should look ready for sharp text to be composited later.""",
    """Using the custom art image as the card art, design a polished textless overlay matching the official Riftbound Irelia Fervent showcase frame from the reference image.

This is not a new illustration. Keep the custom art intact and full bleed. Only add the card UI: refined gold ornamental frame, stat frames, green title banner, black type bar, translucent lower rules/flavor panels and footer ornaments.

Remove all typography from the UI. Empty text fields only. No words, no numerals, no unreadable placeholder marks. Match official card proportions and placement as closely as possible. Crisp, premium trading card finish.""",
]


def main() -> int:
    out_dir = ROOT / "ai_textless_polish"
    out_dir.mkdir(exist_ok=True)
    client = genai.Client(api_key=read_key(ROOT / "api_key.txt"))
    art = Image.open(ROOT / "prepared" / "irel1_card_canvas_745x1040.png")
    ref = Image.open(ROOT / "reference_irelia_fervent_card.webp")

    for i, prompt in enumerate(PROMPTS, 1):
        print(f"Generating textless polish attempt {i}...")
        response = client.models.generate_content(
            model="gemini-3-pro-image-preview",
            contents=[prompt, art, ref],
        )
        saved = False
        for part_index, part in enumerate(response.parts, 1):
            if part.inline_data:
                mime = part.inline_data.mime_type or "image/png"
                ext = {"image/png": "png", "image/jpeg": "jpg", "image/webp": "webp"}.get(mime, "img")
                path = out_dir / f"textless_polish_{i:02d}_{part_index:02d}.{ext}"
                path.write_bytes(part.inline_data.data)
                with Image.open(path) as im:
                    print(path, mime, im.size, im.mode)
                saved = True
            elif part.text:
                print(part.text)
        if not saved:
            print("No image returned")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
