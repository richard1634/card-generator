import sys
import time
from pathlib import Path
from google import genai
from PIL import Image

ROOT = Path(r"C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a")
API_KEY_PATH = ROOT / "api_key.txt"
OUT_DIR = ROOT / "akali_card_final_artist_v3_4k"

# The chosen pristine border card
BASE_REF = ROOT / "akali_card_overlay_custom_v2_4k" / "akali_custom_card_v2_02.jpg"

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
    
    print("Starting generation of 2 Final Akali Cards (AI Inpainting Edit)...", flush=True)
    
    total_images = 2
    for idx in range(1, total_images + 1):
        final_path = OUT_DIR / f"akali_final_artist_v3_{idx:02d}.jpg"
        if final_path.exists():
            final_path.unlink()
            
        full_prompt = """You are a master graphic designer and photo editor specializing in precise inpainting. Output at the absolute maximum 4K resolution, highest possible fidelity.
Input Image 1: The original master card. This image is absolutely perfect, EXCEPT for two words in the bottom right corner.

CRITICAL INSTRUCTIONS:
1. DELICATE INPAINTING: You are performing a surgical text replacement. Locate the tiny artist credit in the bottom right corner that currently says "sugar free".
2. REPLACE TEXT: Erase the words "sugar free" and replace them with "Arcane Labs".
3. EXACT STYLING: The new text "Arcane Labs" MUST use the exact same font size, weight, styling, color, and precise alignment as the original "sugar free" text. It must blend seamlessly into the existing UI.
4. PRESERVE EVERYTHING ELSE: This is the most important rule. DO NOT redraw, regenerate, blur, or apply any filters to the rest of the card. You must keep every single other pixel exactly the same. The character art, the UI borders, the exact spacing of the UI frame, the background, the logos, and all other text MUST remain 100% perfectly preserved and unaltered."""
        
        max_attempts = 3
        backoff_sec = 6
        
        for attempt in range(1, max_attempts + 1):
            print(f"Generating Precise AI Inpainting Card {idx}/{total_images}...", flush=True)
            try:
                response = client.models.generate_content(
                    model="gemini-3-pro-image-preview",
                    contents=[full_prompt, base_img],
                )
                
                success = False
                for part in response.parts:
                    if part.inline_data:
                        raw_path = OUT_DIR / f"raw_final_artist_v3_{idx:02d}.jpg"
                        raw_path.write_bytes(part.inline_data.data)
                        
                        crop_to_5x7(raw_path, final_path)
                        print(f"Successfully generated 4K card {idx} at: {final_path.name}", flush=True)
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
