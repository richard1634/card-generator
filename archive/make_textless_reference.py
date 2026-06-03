#!/usr/bin/env python3
"""Create a textless official-card reference plate for AI transfer prompts."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter


ROOT = Path(__file__).resolve().parent
OUT = ROOT / "prepared" / "reference_irelia_fervent_textless_guide.png"


def blur_fill(im: Image.Image, box, blur=10):
    crop = im.crop(box).filter(ImageFilter.GaussianBlur(blur))
    im.paste(crop, box)


def main():
    im = Image.open(ROOT / "reference_irelia_fervent_card.webp").convert("RGBA").resize((745, 1040))
    d = ImageDraw.Draw(im, "RGBA")

    # Blank text/number zones while preserving the actual UI geometry.
    blur_fill(im, (53, 47, 122, 123), 12)
    d.ellipse((55, 50, 120, 120), fill=(28, 24, 58, 235))

    blur_fill(im, (602, 50, 690, 130), 12)
    d.rectangle((614, 58, 682, 121), fill=(182, 144, 50, 105))

    d.rectangle((75, 545, 410, 576), fill=(12, 11, 20, 232))
    d.polygon([(77, 590), (397, 590), (374, 664), (77, 664)], fill=(60, 151, 45, 248))
    d.rectangle((72, 704, 696, 858), fill=(18, 16, 32, 152))
    d.rectangle((72, 890, 614, 944), fill=(16, 16, 22, 155))
    d.rectangle((26, 993, 714, 1030), fill=(25, 20, 28, 80))

    OUT.parent.mkdir(exist_ok=True)
    im.save(OUT)
    print(OUT)


if __name__ == "__main__":
    main()
