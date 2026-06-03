#!/usr/bin/env python3
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

folder = Path("ai_overlay_attempts_chroma")
paths = sorted(folder.glob("*.jpg"))
thumb_w = 360
thumb_h = 500
sheet = Image.new("RGB", (thumb_w * 3, (thumb_h + 36) * 2), "white")
draw = ImageDraw.Draw(sheet)
for i, p in enumerate(paths[:6]):
    im = Image.open(p).convert("RGB")
    im.thumbnail((thumb_w, thumb_h), Image.Resampling.LANCZOS)
    x = (i % 3) * thumb_w
    y = (i // 3) * (thumb_h + 36)
    sheet.paste(im, (x + (thumb_w - im.width) // 2, y + 28))
    draw.text((x + 8, y + 6), p.name, fill="black")
Path("final_cards").mkdir(exist_ok=True)
sheet.save("final_cards/ai_overlay_attempts_chroma_contact.jpg", quality=95)
print("final_cards/ai_overlay_attempts_chroma_contact.jpg")
