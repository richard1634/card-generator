import sys
import time
from pathlib import Path
from google import genai
from PIL import Image

ROOT = Path(r"C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a")
API_KEY_PATH = ROOT / "api_key.txt"
OUT_DIR = ROOT / "irelia_stained_glass_v2_outputs"

# References
CHAR_REF = Path(r"C:\Users\leric\Downloads\663441_in_1000x1000.jpg")

CARD_SIZE = (745, 1043) # 5:7 ratio, ~1K

# 5 different creative stylistic concepts, all with her front and center and stained glass filling the background
CONCEPTS = [
    ("Art Nouveau Masterpiece: Elegant, flat graphical illustration with thick outlines, flowing hair, and ornate shapes (like Alphonse Mucha). The character herself is rendered in a stylized illustrative way that perfectly matches the massive, intricate stained glass mandala filling the entire background behind her.", "01_art_nouveau"),
    ("Gothic Stained Glass Literal: The character herself looks like she is part of a real, physical gothic stained glass window. She is rendered in flat geometric shards of colorful glass with thick dark lead lines separating the colors. She is perfectly centered, blending directly into the glass background.", "02_literal_glass"),
    ("Ethereal Watercolor & Ink: A highly stylized graphic illustration using vibrant, luminous watercolor washes and crisp dark ink outlines. She stands front and center in this unique painted style, perfectly complementing the brightly colored, glowing stained glass window filling the back.", "03_watercolor_ink"),
    ("Tarot Card Graphic Design: A highly stylized, flat 2D graphic design aesthetic similar to a mystical, premium tarot card. Perfect symmetry, bold solid colors, and gold foil accents. She is front and center, with a geometric, abstract stained glass pattern directly behind her.", "04_tarot_graphic"),
    ("Vibrant Cel-Shaded Anime/Comic: A high-end, stylized cel-shaded 2D aesthetic with incredibly vibrant colors, thick outlines, and sharp dramatic shadows. She is standing powerfully in the dead center, set against a majestic, brightly glowing stained glass background.", "05_cel_shaded")
]

def crop_to_5x7(raw_path: Path, target_path: Path) -> Path:
    im = Image.open(raw_path).convert("RGB")
    w, h = im.size
    target_ratio = 5 / 7

    if w / h > target_ratio:
        new_w = round(h * target_ratio)
        left = (w - new_w) // 2
        im = im.crop((left, 0, left + new_w, h))
    else:
        new_h = round(w / target_ratio)
        top = (h - new_h) // 2
        im = im.crop((0, top, w, top + new_h))

    im = im.resize(CARD_SIZE, Image.Resampling.LANCZOS)
    im.save(target_path, quality=95)
    return target_path

def main():
    OUT_DIR.mkdir(exist_ok=True, parents=True)
    
    if not API_KEY_PATH.exists():
        print(f"ERROR: API key file not found", flush=True)
        return 1
        
    api_key = API_KEY_PATH.read_text(encoding="utf-8").strip()
    client = genai.Client(api_key=api_key)
    
    char_img = Image.open(CHAR_REF).convert("RGB")
    
    print("Starting generation of 5 Stylized Irelia Stained Glass Concepts...", flush=True)
    
    for idx, (concept_desc, prefix) in enumerate(CONCEPTS, start=1):
        final_path = OUT_DIR / f"irelia_glass_style_{prefix}.jpg"
        if final_path.exists():
            final_path.unlink()
            
        full_prompt = f"""You are a master illustrator and graphic artist known for unique, highly stylized 2D artwork. 
Input Image 1: CHARACTER REFERENCE. This is Irelia. Keep her facial structure, hair color, clothing, and general identity.

CREATE A BRAND NEW IMAGE FROM SCRATCH based on this concept:
{concept_desc}

CRITICAL COMPOSITION INSTRUCTIONS:
- Irelia MUST be perfectly centered, standing front and center.
- The stained glass MUST be directly behind her, filling and covering the entire background completely.
- DO NOT USE A PHOTOREALISTIC 3D CGI STYLE. Use the specific, unique 2D artistic style requested in the concept description so that the character seamlessly matches the stained glass aesthetic.
- DO NOT add any text or UI overlays. Just pure artwork.
- Aspect ratio: 5:7 vertical framing."""
        
        max_attempts = 3
        backoff_sec = 6
        
        for attempt in range(1, max_attempts + 1):
            print(f"Generating Stained Glass Style Concept {idx}/5 ({prefix})...", flush=True)
            try:
                response = client.models.generate_content(
                    model="gemini-3-pro-image-preview",
                    contents=[full_prompt, char_img],
                )
                
                success = False
                for part in response.parts:
                    if part.inline_data:
                        mime = part.inline_data.mime_type or "image/jpeg"
                        ext = {"image/png": "png", "image/jpeg": "jpg", "image/webp": "webp"}.get(mime, "jpg")
                        raw_path = OUT_DIR / f"raw_glass_style_{idx:02d}.{ext}"
                        raw_path.write_bytes(part.inline_data.data)
                        
                        crop_to_5x7(raw_path, final_path)
                        print(f"Successfully generated concept {idx} at: {final_path.name}", flush=True)
                        success = True
                        break
                        
                if success:
                    if idx < 5:
                        time.sleep(15)
                    break 
                    
            except Exception as e:
                print(f"Attempt {attempt} failed with error: {e}", flush=True)
                if attempt < max_attempts:
                    time.sleep(backoff_sec)
                    backoff_sec *= 1.5
                    
    print("Batch generation complete!", flush=True)
    return 0

if __name__ == "__main__":
    sys.exit(main())
