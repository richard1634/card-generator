import sys
import time
from pathlib import Path
from google import genai
from PIL import Image

ROOT = Path(r"C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a")
API_KEY_PATH = ROOT / "api_key.txt"
OUT_DIR = ROOT / "irelia_climber_card_outputs"

# Use the generated Card 01 as the strict baseline reference
BASE_REF = OUT_DIR / "irelia_climber_card_01.jpg"

CARD_SIZE = (2857, 4000)

def crop_and_upscale(raw_path: Path, target_path: Path) -> Path:
    """Crops a raw image to 5:7 aspect ratio and upscales it to 4K using Lanczos filtering for maximum text sharpness."""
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
        
    if not BASE_REF.exists():
        print(f"ERROR: Base card not found at: {BASE_REF}", flush=True)
        return 1
        
    api_key = API_KEY_PATH.read_text(encoding="utf-8").strip()
    client = genai.Client(api_key=api_key)
    
    base_img = Image.open(BASE_REF).convert("RGB")
    
    print("Starting generation of 3 Irelia Cards with 'Arcane Labs' text edit (AI nano banana pro)...", flush=True)
    
    total_images = 3
    for idx in range(1, total_images + 1):
        final_path = OUT_DIR / f"irelia_climber_card_nano_{idx:02d}.jpg"
        if final_path.exists():
            final_path.unlink()
            
        full_prompt = """You are an ultra-precise image editor. Output at the absolute highest possible quality.
Input Image 1: The finalized TCG card illustration of Irelia.

CRITICAL INSTRUCTIONS:
1. Locate the text "Pandart Studio" at the very bottom right margin (beside the feather/quill icon).
2. Replace ONLY the words "Pandart Studio" with "Arcane Labs". It should read "Arcane Labs • ©2025RGI".
3. Use the exact same font, styling, italicization, size, alignment, and color. Ensure the text remains extremely sharp and clear.
4. DO NOT change, warp, or move anything else on the card whatsoever. The rest of the card (her face, hand, dandelion, red battle armor, frame borders, rules text, and other icons) MUST be pixel-for-pixel identical to the input card."""
        
        max_attempts = 3
        backoff_sec = 6
        
        for attempt in range(1, max_attempts + 1):
            print(f"Generating Card {idx}/{total_images} (Attempt {attempt})...", flush=True)
            try:
                response = client.models.generate_content(
                    model="gemini-3-pro-image-preview",
                    contents=[full_prompt, base_img],
                )
                
                success = False
                for part in response.parts:
                    if part.inline_data:
                        raw_path = OUT_DIR / f"raw_irelia_card_nano_{idx:02d}.jpg"
                        raw_path.write_bytes(part.inline_data.data)
                        
                        crop_and_upscale(raw_path, final_path)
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
