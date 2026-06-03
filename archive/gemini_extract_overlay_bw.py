#!/usr/bin/env python3
"""Ask Gemini for overlay extractions on pure white and pure black backgrounds."""

from __future__ import annotations

from pathlib import Path

from google import genai
from PIL import Image


ROOT = Path(__file__).resolve().parent


def read_key(path: Path) -> str:
    return path.read_text(encoding="utf-8").strip()


PROMPTS = [
    (
        "white",
        """Extract only the card UI overlay from this flattened Riftbound Irelia Fervent card.

Remove all character illustration and all background artwork. Replace every removed art/background pixel with perfectly flat pure white (#ffffff).

Preserve the card overlay exactly: gold frame and ornaments, cost circle and number, top-right stat box and number, shield icon, black type strip, green nameplate, all printed text, rules text, flavor text, dark lower panels, footer text, rarity gem, bottom-right green icon.

Do not use transparency or checkerboard. Do not redesign the card. Do not add any new art. The only background outside the overlay must be uniform pure white, suitable for chroma/luma keying.""",
    ),
    (
        "black",
        """Extract only the card UI overlay from this flattened Riftbound Irelia Fervent card.

Remove all character illustration and all background artwork. Replace every removed art/background pixel with perfectly flat pure black (#000000).

Preserve the card overlay exactly: gold frame and ornaments, cost circle and number, top-right stat box and number, shield icon, black type strip, green nameplate, all printed text, rules text, flavor text, dark lower panels, footer text, rarity gem, bottom-right green icon.

Do not use transparency or checkerboard. Do not redesign the card. Do not add any new art. The only background outside the overlay must be uniform pure black, suitable for chroma/luma keying.""",
    ),
]


def main() -> int:
    out_dir = ROOT / "ai_overlay_bw"
    out_dir.mkdir(exist_ok=True)
    client = genai.Client(api_key=read_key(ROOT / "api_key.txt"))
    source = Image.open(ROOT / "reference_irelia_fervent_card.webp")
    for label, prompt in PROMPTS:
        print(f"Generating {label} matte overlay...")
        response = client.models.generate_content(
            model="gemini-3-pro-image-preview",
            contents=[prompt, source],
        )
        for part_index, part in enumerate(response.parts, 1):
            if part.inline_data:
                mime = part.inline_data.mime_type or "image/jpeg"
                ext = {"image/png": "png", "image/jpeg": "jpg", "image/webp": "webp"}.get(mime, "img")
                path = out_dir / f"overlay_{label}_{part_index:02d}.{ext}"
                path.write_bytes(part.inline_data.data)
                with Image.open(path) as im:
                    print(path, mime, im.size, im.mode)
            elif part.text:
                print(part.text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
