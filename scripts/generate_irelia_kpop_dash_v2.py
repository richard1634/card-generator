import sys
import time
from pathlib import Path
from google import genai
from PIL import Image

ROOT = Path(r"C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a")
API_KEY_PATH = ROOT / "api_key.txt"
OUT_DIR = ROOT / "irelia_kpop_dash_v2_concepts"

# References
STYLE_REF = Path(r"C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a\irelia_ionia_docks_v4_outputs\irelia_docks_v4_07_embrace_01.jpg")

CARD_SIZE = (745, 1043) # 5:7 ratio, 1K "cheap/fast" drafts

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
    
    style_img = Image.open(STYLE_REF).convert("RGB")
    
    print("Starting generation of 7 Casual Dash Concepts...", flush=True)
    
    for idx in range(1, 8):
        final_path = OUT_DIR / f"irelia_casual_dash_{idx:02d}.jpg"
        if final_path.exists():
            final_path.unlink()
            
        full_prompt = f"""You are a master character artist and illustrator.
Input Image 1: STYLE REFERENCE. You MUST use the exact same beautiful, high-end 3D animation art style as this image.

CREATE A BRAND NEW IMAGE FROM SCRATCH:
CHARACTER: Irelia from League of Legends.
OUTFIT: Very casual but stylish streetwear. She is wearing a cute crop top and fashionable jeans. DO NOT make it look cyberpunk or overly futuristic. Keep it grounded, clean, and trendy.

ACTION: She is in the middle of a lightning-fast DASH attack! She is lunging forward extremely fast with dynamic motion blur and speed lines.
CRITICAL WEAPON DETAIL: She is NOT holding her blades in her hands. Instead, her multiple metallic blades are FLOATING magically in the air, gathering together to form a sharp point/spearhead formation directly ahead of her as she dashes forward.

CRITICAL FRAMING:
- Aspect ratio is 5:7 vertical framing.
- You MUST position Irelia high up in the top-center of the image (chest-up or waist-up portrait). She must fill the general top area of the artwork for card display, giving plenty of room at the bottom for text.

BACKGROUND: A clean, blurred background with dynamic speed lines to emphasize the extreme momentum of her dash, matching the casual but intense vibe."""
        
        max_attempts = 3
        backoff_sec = 6
        
        for attempt in range(1, max_attempts + 1):
            print(f"Generating Dash Concept {idx}/7...", flush=True)
            try:
                response = client.models.generate_content(
                    model="gemini-3-pro-image-preview",
                    contents=[full_prompt, style_img],
                )
                
                success = False
                for part in response.parts:
                    if part.inline_data:
                        mime = part.inline_data.mime_type or "image/jpeg"
                        ext = {"image/png": "png", "image/jpeg": "jpg", "image/webp": "webp"}.get(mime, "jpg")
                        raw_path = OUT_DIR / f"raw_casual_dash_{idx:02d}.{ext}"
                        raw_path.write_bytes(part.inline_data.data)
                        
                        crop_to_5x7(raw_path, final_path)
                        print(f"Successfully generated concept {idx} at: {final_path.name}", flush=True)
                        success = True
                        break
                        
                if success:
                    if idx < 7:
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
