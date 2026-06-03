import sys
import time
from pathlib import Path
from google import genai
from PIL import Image

ROOT = Path(r"C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a")
API_KEY_PATH = ROOT / "api_key.txt"
OUT_DIR = ROOT / "akali_gloss_maps_v4"

# The master card image provided by the user
BASE_REF = Path(r"C:\Users\leric\Downloads\downloaded_imagec3146.png")

CARD_SIZE = (2857, 4000) 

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

    # High-quality Lanczos upscaling to 4K
    im = im.resize(CARD_SIZE, Image.Resampling.LANCZOS)
    im.save(target_path, quality=100, subsampling=0)
    return target_path

def main():
    OUT_DIR.mkdir(exist_ok=True, parents=True)
    
    if not API_KEY_PATH.exists():
        print(f"ERROR: API key file not found", flush=True)
        return 1
        
    api_key = API_KEY_PATH.read_text(encoding="utf-8").strip()
    client = genai.Client(api_key=api_key)
    
    try:
        base_img = Image.open(BASE_REF).convert("RGB")
    except Exception as e:
        print(f"ERROR loading reference image: {e}")
        return 1
    
    print("Starting generation of 3 K/DA Depth Maps with Pure White Logos on Black Background...", flush=True)
    
    total_images = 3
    for idx in range(1, total_images + 1):
        final_path = OUT_DIR / f"akali_depth_map_{idx:02d}.jpg"
        if final_path.exists():
            final_path.unlink()
            
        full_prompt = """You are a master print designer creating a precise Spot UV Gloss Mask / Depth Map for a physical trading card. Output at the absolute maximum 4K resolution, highest possible fidelity.
Input Image 1: The finalized trading card artwork.

CRITICAL INSTRUCTIONS ON COLORS:
1. The entire depth map MUST be solid black (#000000) by default.
2. The ONLY white (#FFFFFF) elements in the entire image must be the repeating "K/DA" logos in the background.
3. The background space *between* the logos must be solid black (#000000).
4. The repeating K/DA logos themselves must be solid, pure, bright white (#FFFFFF) so they pop out as a gloss varnish layer.
5. The silhouette of the person (Akali, her weapons, hair, clothes) and all UI borders, text boxes, and text MUST be completely masked out in solid black (#000000) over the background. The white logos must be perfectly hidden behind them.
6. Absolutely no white areas are allowed except for the K/DA logos themselves. The background color of the card is black, and the logos are white.

Summary of color mapping:
- Background space = solid black (#000000)
- Repeating K/DA logo symbols = pure white (#FFFFFF)
- Akali foreground silhouette = solid black (#000000)
- UI card frame, text boxes, text = solid black (#000000)"""
        
        max_attempts = 3
        backoff_sec = 6
        
        for attempt in range(1, max_attempts + 1):
            print(f"Generating Depth Map {idx}/{total_images}...", flush=True)
            try:
                response = client.models.generate_content(
                    model="gemini-3-pro-image-preview",
                    contents=[full_prompt, base_img],
                )
                
                success = False
                for part in response.parts:
                    if part.inline_data:
                        raw_path = OUT_DIR / f"raw_depth_map_{idx:02d}.jpg"
                        raw_path.write_bytes(part.inline_data.data)
                        
                        crop_to_5x7(raw_path, final_path)
                        print(f"Successfully generated 4K depth map {idx} at: {final_path.name}", flush=True)
                        success = True
                        break
                        
                if success:
                    if idx < total_images:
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
