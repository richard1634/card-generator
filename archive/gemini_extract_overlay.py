#!/usr/bin/env python3
"""Ask Gemini/Nano Banana Pro to extract a clean card overlay from a flattened card."""

from __future__ import annotations

import argparse
from pathlib import Path

from google import genai
from PIL import Image


PROMPTS = [
    """Create a clean transparent PNG overlay from this trading card image.

Preserve ONLY the card user-interface overlay exactly: all gold frame lines, corner ornaments, cost circle, top-right stat box, icons, type bar, green nameplate, name text, rules text, flavor text, footer text, rarity gem, copyright line, and bottom-right icon.

Remove the entire character illustration and all background artwork underneath. Where art was removed, make it fully transparent alpha. Do not redraw or redesign the overlay. Do not change text, numbers, fonts, colors, layout, or positions. The result should be an overlay layer that can be placed over different artwork.""",
    """Turn this flattened card into a transparent overlay asset.

Keep the printed card frame, labels, icons, text, stat numbers, green name plate, dark rules panels, footer, and all decorative UI elements in their exact original positions. Delete the champion artwork, petals, hair, face, body, weapons, and all background art behind the UI. Output only the card interface overlay on a transparent background. Avoid inventing new design details.""",
    """Extract the card template layer from this image.

The output should look like a production PNG overlay: transparent empty art area, with only the card's UI, text, frame, stat widgets, nameplate, rules box, flavor box, footer, icons, and gold trim visible. Do not include any of the original character painting or scene background. Preserve the original overlay as closely as possible.""",
]

CHROMA_PROMPTS = [
    """Extract the card interface overlay from this flattened trading card image.

Output a single PNG-like image with a pure solid magenta background (#ff00ff) wherever the artwork has been removed. Do NOT use checkerboard transparency. Preserve only the original card UI overlay: gold frame lines, cost circle and 5, top-right stat box and 4, icon, black type bar, green Irelia nameplate, rules text, flavor text, lower dark panels, footer text, rarity gem, and bottom right icon.

Remove all character art, hair, face, body, petals, blades, and illustration background. The magenta background must be perfectly flat and uniform so it can be keyed out. Keep card UI/text/layout/colors as close to the original as possible.""",
    """Create a clean card overlay extraction on a pure blue-screen background.

Replace all non-UI artwork with exactly solid RGB blue #0000ff. Keep only the card overlay elements: frame, stats, type strip, nameplate, rules box, text, icons, flavor box, footer and gold ornaments. No checkerboard pattern, no transparency preview, no character art, no background art. Preserve the official overlay positions and text exactly.""",
    """Make an overlay asset from this card. Use a uniform neon green background (#00ff00) for removed areas.

Everything that is character illustration or background art should become pure green. Everything that is card UI should remain: gold lines, cost/stat widgets, green nameplate, black/purple rules panel, white text, icons, flavor strip, footer. Do not redesign the overlay. No checkerboard. No shadows from the removed art.""",
]


def read_key(path: Path) -> str:
    key = path.read_text(encoding="utf-8").strip()
    if not key or key == "PASTE_YOUR_GEMINI_API_KEY_HERE":
        raise RuntimeError(f"Put your Gemini API key in {path}")
    return key


def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default="reference_irelia_fervent_card.webp")
    parser.add_argument("--api-key-file", default="api_key.txt")
    parser.add_argument("--out-dir", default="ai_overlay_attempts")
    parser.add_argument("--model", default="gemini-3-pro-image-preview")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    client = genai.Client(api_key=read_key(Path(args.api_key_file)))
    source = Image.open(args.input)

    prompts = PROMPTS + CHROMA_PROMPTS
    for i, prompt in enumerate(prompts, 1):
        print(f"Generating overlay extraction attempt {i}...")
        response = client.models.generate_content(
            model=args.model,
            contents=[prompt, source],
        )
        saved = False
        for part_index, part in enumerate(response.parts, 1):
            if part.inline_data is not None:
                data = part.inline_data.data
                mime_type = part.inline_data.mime_type or "image/png"
                suffix = {
                    "image/png": "png",
                    "image/jpeg": "jpg",
                    "image/webp": "webp",
                }.get(mime_type, "img")
                path = out_dir / f"overlay_ai_attempt_{i:02d}_{part_index:02d}.{suffix}"
                path.write_bytes(data)
                with Image.open(path) as image:
                    print(f"saved {path} mime={mime_type} mode={image.mode} size={image.size}")
                saved = True
            elif part.text:
                print(part.text)
        if not saved:
            print(f"No image returned for attempt {i}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
