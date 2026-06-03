#!/usr/bin/env python3
from pathlib import Path

from google import genai
from PIL import Image


PROMPTS = [
    (
        "overlay",
        "final_cards/ai_overlay_attempt_05_keyed.png",
        """Clean and sharpen this extracted trading-card overlay asset.

Make the gold frame lines, cost/stat widgets, green nameplate, dark rules panels, white text, footer text, icons, and decorative UI crisp and readable. Remove chroma-key edge bleed, JPEG noise, checkerboard remnants, jagged edges, color fringing, and ghost artifacts. Preserve the exact layout, numbers, words, icons, and overall design. Do not add a character or background art. Keep it as an overlay-style asset.""",
    ),
    (
        "composite",
        "final_cards/irelia_ai_overlay_attempt_05_composite.png",
        """Clean and sharpen the card UI overlay in this finished custom trading-card image.

Improve only the overlay quality: make gold frame lines cleaner, text sharper, nameplate cleaner, rules box more readable, and icons less noisy. Preserve the underlying Irelia artwork and the exact card layout. Do not redesign the card. Do not change the text, numbers, colors, or positions. Remove checkerboard artifacts, chroma-key remnants, JPEG edge noise, and ghosting from the overlay.""",
    ),
]


def read_key(path: Path) -> str:
    return path.read_text(encoding="utf-8").strip()


def main() -> int:
    client = genai.Client(api_key=read_key(Path("api_key.txt")))
    out_dir = Path("ai_overlay_sharpened")
    out_dir.mkdir(exist_ok=True)
    for label, source_path, prompt in PROMPTS:
        print(f"sharpening {label}")
        source = Image.open(source_path)
        response = client.models.generate_content(
            model="gemini-3-pro-image-preview",
            contents=[prompt, source],
        )
        for part_index, part in enumerate(response.parts, 1):
            if part.inline_data:
                mime = part.inline_data.mime_type or "image/jpeg"
                ext = {"image/png": "png", "image/jpeg": "jpg", "image/webp": "webp"}.get(mime, "img")
                path = out_dir / f"{label}_sharpened_{part_index:02d}.{ext}"
                path.write_bytes(part.inline_data.data)
                with Image.open(path) as im:
                    print(path, mime, im.size, im.mode)
            elif part.text:
                print(part.text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
