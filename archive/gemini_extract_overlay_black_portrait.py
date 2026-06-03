#!/usr/bin/env python3
"""Retry a portrait black-background overlay extraction."""

from pathlib import Path

from google import genai
from PIL import Image


ROOT = Path(__file__).resolve().parent


def main() -> int:
    client = genai.Client(api_key=(ROOT / "api_key.txt").read_text(encoding="utf-8").strip())
    source = Image.open(ROOT / "reference_irelia_fervent_card.webp")
    prompt = """Extract the card UI overlay from this exact portrait Riftbound card.

Keep the output as a VERTICAL portrait card with the exact same aspect ratio and composition as the input card. Do not rotate, crop, make landscape, or redesign the card.

Remove only the character illustration and background artwork. Replace all removed art/background areas with perfectly flat pure black (#000000).

Preserve every card overlay element in its exact position: gold border and corner ornaments, top-left cost circle and number, top-right stat box and number, shield icon, type strip, green Irelia nameplate, rules text, flavor text, dark lower panels, footer text, rarity gem, bottom-right green icon.

No transparency, no checkerboard, no new artwork. The only background behind removed art must be uniform pure black so it can be keyed out."""
    out_dir = ROOT / "ai_overlay_bw"
    out_dir.mkdir(exist_ok=True)
    response = client.models.generate_content(
        model="gemini-3-pro-image-preview",
        contents=[prompt, source],
    )
    for part_index, part in enumerate(response.parts, 1):
        if part.inline_data:
            mime = part.inline_data.mime_type or "image/jpeg"
            ext = {"image/png": "png", "image/jpeg": "jpg", "image/webp": "webp"}.get(mime, "img")
            path = out_dir / f"overlay_black_portrait_{part_index:02d}.{ext}"
            path.write_bytes(part.inline_data.data)
            with Image.open(path) as im:
                print(path, mime, im.size, im.mode)
        elif part.text:
            print(part.text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
