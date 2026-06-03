import sys
import time
from pathlib import Path
from google import genai
from PIL import Image

ROOT = Path(r"C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a")
API_KEY_PATH = ROOT / "api_key.txt"
OUT_DIR = ROOT / "irelia_bunny_05_stage"

REF_IMG = Path(r"C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a\irelia_bunny_04_remix_shirt\irelia_bunny_shirt_remix_05.jpg")

CARD_SIZE = (1500, 2100) # 2K resolution at 5:7 ratio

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
    im.save(target_path, quality=98)
    return target_path

def main():
    OUT_DIR.mkdir(exist_ok=True, parents=True)
    
    if not API_KEY_PATH.exists():
        print(f"ERROR: API key file not found", flush=True)
        return 1
        
    api_key = API_KEY_PATH.read_text(encoding="utf-8").strip()
    client = genai.Client(api_key=api_key)
    
    try:
        ref_image = Image.open(REF_IMG).convert("RGB")
    except Exception as e:
        print(f"ERROR loading reference image: {e}")
        return 1
    
    print("Starting generation of 5 Remixed Bunny 05 (Big Stage Screen) Concepts at 2K...", flush=True)
    
    prompt = """You are a master 3D character artist for high-end League of Legends cinematics.
Input Image 1: EXACT COMPOSITION, POSE, CHARACTER, AND OUTFIT REFERENCE. You MUST recreate this exact beautiful image, but apply the following CRITICAL background change:

1. BACKGROUND (CRITICAL NEW FIX): Replace the current background entirely with a MASSIVE, realistic concert/music stage screen right behind her. The big stage screen should display 'K/DA' in huge glowing neon or LED graphics. The environment must look incredibly natural, grounded, and like a real high-end stadium stage. Absolutely NO chaotic AI artifacts or messy floating objects in the background. The lighting from the massive screen should wrap naturally around Irelia.
2. PRESERVE EVERYTHING ELSE: You MUST perfectly preserve everything about Irelia. Keep her beautiful face, incredibly long flowing dark hair, the white distressed crop top with 'IONIA' on it, the blue denim bunny hat with 'K/DA' on it, her floating metallic Ionian tiara under the hat, and her sharp metallic swords floating behind her. Change nothing else about her pose, expression, or clothing.
3. STYLE: Maintain the exact same premium, flawless high-end 3D CGI cinematic character render style with perfect studio-quality lighting and realistic skin textures.

CRITICAL NEGATIVE PROMPT: DO NOT put any text overlays or watermarks on the art itself. The ONLY text allowed is 'IONIA' on the shirt, 'K/DA' on the hat, and 'K/DA' on the big background stage screen. DO NOT write anything else.

CRITICAL FRAMING:
- Maintain the exact vertical portrait aspect ratio (5:7).
- Position her exactly as she is in the reference image.
"""
    
    total_images = 5
    for idx in range(1, total_images + 1):
        final_path = OUT_DIR / f"irelia_bunny_stage_{idx:02d}.jpg"
        
        if final_path.exists():
            final_path.unlink()
            
        max_attempts = 3
        backoff_sec = 6
        
        for attempt in range(1, max_attempts + 1):
            print(f"Generating 2K Stage Remix Concept {idx}/{total_images}...", flush=True)
            try:
                response = client.models.generate_content(
                    model="gemini-3-pro-image-preview",
                    contents=[prompt, ref_image],
                )
                
                success = False
                for part in response.parts:
                    if part.inline_data:
                        mime = part.inline_data.mime_type or "image/jpeg"
                        ext = {"image/png": "png", "image/jpeg": "jpg", "image/webp": "webp"}.get(mime, "jpg")
                        raw_path = OUT_DIR / f"raw_stage_{idx:02d}.{ext}"
                        raw_path.write_bytes(part.inline_data.data)
                        
                        crop_to_5x7(raw_path, final_path)
                        print(f"Successfully generated 2K concept {idx} at: {final_path.name}", flush=True)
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
