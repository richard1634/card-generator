#!/usr/bin/env python3
from pathlib import Path
from PIL import Image


def cover_resize(image: Image.Image, size: tuple[int, int]) -> Image.Image:
    src_w, src_h = image.size
    dst_w, dst_h = size
    scale = max(dst_w / src_w, dst_h / src_h)
    new_w, new_h = round(src_w * scale), round(src_h * scale)
    resized = image.resize((new_w, new_h), Image.Resampling.LANCZOS)
    left = (new_w - dst_w) // 2
    top = (new_h - dst_h) // 2
    return resized.crop((left, top, left + dst_w, top + dst_h))


art = Image.open(r"C:\Users\leric\Downloads\irel1.jpg").convert("RGB")
out = cover_resize(art, (745, 1040))
Path("prepared").mkdir(exist_ok=True)
out.save("prepared/irel1_card_canvas_745x1040.png")
print("prepared/irel1_card_canvas_745x1040.png")
