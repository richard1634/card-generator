#!/usr/bin/env python3
from pathlib import Path

from google import genai
from PIL import Image


PROMPTS = [
    """You are extracting a trading card UI overlay from a flattened card.

Return ONLY the card overlay on a pure solid chroma background #00ff00.

Keep: gold frame, cost 5 widget, stat 4 widget, shield icon, type strip, green Irelia nameplate, DEFLECT keyword, all rules text, the dark translucent rules panel, flavor text box, footer text, rarity gem, bottom-right icon, all card UI lines and ornaments.

Remove completely: character face, hair, body, clothing, blades, petals, background illustration, lighting from the art, silhouettes, shadows from the art, and any remaining character shape. The removed area must be exactly flat #00ff00, with no checkerboard, no ghost silhouette, no gray blocks, no art shadows.

Do not redesign the UI. Preserve the original overlay layout, text, colors, and positions as closely as possible.""",
    """Create a clean chroma-key overlay asset from this Riftbound-style card.

Use a perfectly flat solid cyan background #00ffff for all removed art. Keep only the printed card UI overlay, including the lower black/purple translucent rules and flavor panels. No character silhouette. No background art. No checkerboard. No leftovers from the original illustration. The overlay text should remain readable and positioned like the original card.""",
    """Remove the illustration layer from this trading card and leave the interface layer.

All non-interface pixels must become pure magenta #ff00ff. Keep the entire card interface, including semi-transparent dark rules panels, green name bar, gold borders, top stat boxes, icons, footer, and all text. Delete every trace of the woman, hair, horns, blades, petals, and scene art. No silhouettes, no shadows, no checkerboard.""",
]


def read_key(path: Path) -> str:
    return path.read_text(encoding="utf-8").strip()


def main() -> int:
    client = genai.Client(api_key=read_key(Path("api_key.txt")))
    source = Image.open("reference_irelia_fervent_card.webp")
    out_dir = Path("ai_overlay_attempts_round2")
    out_dir.mkdir(exist_ok=True)
    for i, prompt in enumerate(PROMPTS, 1):
        print(f"round2 attempt {i}")
        response = client.models.generate_content(
            model="gemini-3-pro-image-preview",
            contents=[prompt, source],
        )
        for part_index, part in enumerate(response.parts, 1):
            if part.inline_data:
                mime = part.inline_data.mime_type or "image/jpeg"
                ext = {"image/png": "png", "image/jpeg": "jpg", "image/webp": "webp"}.get(mime, "img")
                path = out_dir / f"round2_overlay_{i:02d}_{part_index:02d}.{ext}"
                path.write_bytes(part.inline_data.data)
                with Image.open(path) as im:
                    print(path, mime, im.size, im.mode)
            elif part.text:
                print(part.text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
