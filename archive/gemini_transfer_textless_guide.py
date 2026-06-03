#!/usr/bin/env python3
"""Ask Gemini to transfer the textless official guide UI onto custom art."""

from __future__ import annotations

from pathlib import Path

from google import genai
from PIL import Image


ROOT = Path(__file__).resolve().parent


def read_key(path: Path) -> str:
    return path.read_text(encoding="utf-8").strip()


PROMPTS = [
    """Create a finished custom Riftbound-style card.

Image 1 is the exact artwork to use. Preserve it as the underlying illustration and extend it to the rounded card edges.
Image 2 is a textless official-style UI guide. Transfer the card UI layout from image 2 onto image 1: gold frame, top-left blank cost medallion, top-right blank stat box, black type strip, green title banner, lower dark rules panel, flavor strip, footer ornaments, rarity gem and bottom-right icon area.

Do not copy the woman or background from image 2. Do not create any words, numbers, letters, pseudo-text, signatures, or readable marks. Keep all text fields blank and clean for later typography. Make the UI polished and crisp, matching the guide's positions as closely as possible.""",
    """Use the first image as card art and the second image as a textless overlay guide.

The output should be one complete portrait trading card with the first artwork unchanged as much as possible. Add only the non-text user interface from the guide: official-looking gold ornaments, stat widgets, green banner, black type ribbon, translucent rules panel, flavor panel, footer trim.

All typography areas must remain empty. No numerals in cost or might. No letters on type/name/rules/footer. No fake glyphs. Clean premium card finish, same proportions and layout as the guide.""",
]


def main() -> int:
    out_dir = ROOT / "ai_textless_transfer"
    out_dir.mkdir(exist_ok=True)
    client = genai.Client(api_key=read_key(ROOT / "api_key.txt"))
    art = Image.open(ROOT / "prepared" / "irel1_card_canvas_745x1040.png")
    guide = Image.open(ROOT / "prepared" / "reference_irelia_fervent_textless_guide.png")

    for i, prompt in enumerate(PROMPTS, 1):
        print(f"Generating textless transfer attempt {i}...")
        response = client.models.generate_content(
            model="gemini-3-pro-image-preview",
            contents=[prompt, art, guide],
        )
        for part_index, part in enumerate(response.parts, 1):
            if part.inline_data:
                mime = part.inline_data.mime_type or "image/jpeg"
                ext = {"image/png": "png", "image/jpeg": "jpg", "image/webp": "webp"}.get(mime, "img")
                path = out_dir / f"textless_transfer_{i:02d}_{part_index:02d}.{ext}"
                path.write_bytes(part.inline_data.data)
                with Image.open(path) as im:
                    print(path, mime, im.size, im.mode)
            elif part.text:
                print(part.text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
