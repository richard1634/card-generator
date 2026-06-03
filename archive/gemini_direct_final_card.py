#!/usr/bin/env python3
"""Ask Gemini to directly apply the official-style Irelia overlay to the custom art."""

from __future__ import annotations

from pathlib import Path

from google import genai
from PIL import Image


ROOT = Path(__file__).resolve().parent


PROMPTS = [
    """Create a finished custom Riftbound Irelia Fervent card.

Input image 1 is the exact custom artwork to use as the card illustration. Preserve this artwork and extend it under the overlay to the rounded card edges.
Input image 2 is the official Irelia Fervent Riftbound card reference. Match its overlay style, layout, and proportions as closely as possible.

Apply the complete official-looking card overlay directly onto image 1: gold ornamental border, top-left cost circle, top-right might box with shield icon, black champion type strip, green Irelia nameplate, dark translucent rules area, flavor strip, footer, rarity gem, and bottom-right green icon.

Use this exact readable text:
Top-left cost: 5
Top-right might: 4
Type strip: CHAMPION UNIT • IRELIA • IONIA
Name: Irelia
Subtitle: FERVENT
Rules: DEFLECT (Opponents must pay [rainbow rune icon] to choose me with a spell or ability.) When you choose or ready me, give me +1 [shield icon] this turn.
Flavor: "Everyone has a purpose."
Footer: SFD • 225*/221     Bo Chen     ©2025 RGI

Keep the final card vertical portrait, same aspect ratio as the reference. Make it polished, clean, crisp, premium, and official-looking. Do not change the custom character art into the reference art. No extra text, no watermark, no checkerboard.""",
    """Make a high-quality finished trading card using image 1 as the art and image 2 as the exact visual reference for the card frame.

The final output should look like the official Riftbound Irelia Fervent card, but with the custom artwork from image 1. Match the official overlay geometry: gold border, stat widgets, green title banner, type strip, rules panel, flavor panel, footer ornaments, rarity gem, bottom-right green icon.

Render the official card text clearly and accurately:
5
4
CHAMPION UNIT • IRELIA • IONIA
Irelia
FERVENT
DEFLECT (Opponents must pay [rainbow rune icon] to choose me with a spell or ability.)
When you choose or ready me, give me +1 [shield icon] this turn.
"Everyone has a purpose."
SFD • 225*/221
Bo Chen
©2025 RGI

Prioritize clean overlay polish and correct placement. Preserve custom art. Same portrait card aspect ratio as the reference.""",
]


def main() -> int:
    out_dir = ROOT / "ai_direct_final"
    out_dir.mkdir(exist_ok=True)
    client = genai.Client(api_key=(ROOT / "api_key.txt").read_text(encoding="utf-8").strip())
    art = Image.open(ROOT / "prepared" / "irel1_card_canvas_745x1040.png")
    ref = Image.open(ROOT / "reference_irelia_fervent_card.webp")

    for i, prompt in enumerate(PROMPTS, 1):
        print(f"Generating direct final attempt {i}...")
        response = client.models.generate_content(
            model="gemini-3-pro-image-preview",
            contents=[prompt, art, ref],
        )
        for part_index, part in enumerate(response.parts, 1):
            if part.inline_data:
                mime = part.inline_data.mime_type or "image/jpeg"
                ext = {"image/png": "png", "image/jpeg": "jpg", "image/webp": "webp"}.get(mime, "img")
                path = out_dir / f"direct_final_{i:02d}_{part_index:02d}.{ext}"
                path.write_bytes(part.inline_data.data)
                with Image.open(path) as im:
                    print(path, mime, im.size, im.mode)
            elif part.text:
                print(part.text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
