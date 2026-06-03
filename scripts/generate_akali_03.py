import sys
import time
from pathlib import Path
from google import genai
from PIL import Image

ROOT = Path(r"C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a")
API_KEY_PATH = ROOT / "api_key.txt"
OUT_DIR = ROOT / "akali_newjeans_concept_03"

REF_IMG_1 = ROOT / "akali_newjeans_concept_02" / "akali_concept_02_05.jpg"
REF_IMG_2 = ROOT / "akali_newjeans_concept_02" / "akali_concept_02_07.jpg"

CARD_SIZE = (2800, 3920)

def crop_and_resize(raw_path: Path, target_path: Path) -> Path:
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
        ref_image_1 = Image.open(REF_IMG_1).convert("RGB")
        ref_image_2 = Image.open(REF_IMG_2).convert("RGB")
    except Exception as e:
        print(f"ERROR loading reference images: {e}")
        return 1
    
    print("Starting generation of 5 Hyper-Realistic Akali Concepts based on #5 and #7...", flush=True)
    
    prompt = """You are a master 3D character artist for high-end League of Legends cinematics. Create an ultra-premium, masterpiece 4K portrait of K/DA Akali.

Input Image 1 and Input Image 2 are EXTREMELY STRICT references for the exact character likeness, facial structure, and premium hyper-realistic cinematic style you must maintain. You must capture this exact vibe and aesthetic quality.

CHARACTER: K/DA Akali from League of Legends. Maintain the exact beautiful facial structure and realistic skin textures seen in the reference images. She is wearing a pop-star face mic.
OUTFIT (NewJeans Streetwear): She is wearing a stylish, distressed denim beanie/hat (with NO text on it), a white 'K/DA' distressed crop top, baggy cargo pants, and her signature neon mask pulled down around her neck. 
WEAPONS (Daggers): She is dynamically holding her signature dual daggers (a kama and a kunai). DO NOT include floating blades. The daggers must look highly REALISTIC, intensely SHINY (catching the neon stage lights), but also slightly WORN DOWN (battle-tested metal with slight scratches, weathering, and metallic imperfections).
BACKGROUND: A massive K/DA stage screen background at an urban stadium concert.
STYLE: Premium, flawless high-end 3D CGI cinematic character render style with perfect studio-quality lighting, extreme realism, ultra-detailed textures, and deep contrast (matching the references).

CRITICAL NEGATIVE PROMPT: DO NOT put any text on the hat. DO NOT put any text overlays or watermarks on the art itself. The ONLY text allowed is 'K/DA' on the shirt and the massive background stage screen. NO flying swords. NO flat anime style.
"""
    
    total_images = 5
    for idx in range(1, total_images + 1):
        final_path = OUT_DIR / f"akali_concept_03_{idx:02d}.jpg"
        
        if final_path.exists():
            final_path.unlink()
            
        max_attempts = 3
        backoff_sec = 6
        
        for attempt in range(1, max_attempts + 1):
            print(f"Generating Hyper-Realistic Akali Concept {idx}/{total_images}...", flush=True)
            try:
                response = client.models.generate_content(
                    model="gemini-3-pro-image-preview",
                    contents=[prompt, ref_image_1, ref_image_2],
                )
                
                success = False
                for part in response.parts:
                    if part.inline_data:
                        mime = part.inline_data.mime_type or "image/jpeg"
                        ext = {"image/png": "png", "image/jpeg": "jpg", "image/webp": "webp"}.get(mime, "jpg")
                        raw_path = OUT_DIR / f"raw_akali_03_{idx:02d}.{ext}"
                        raw_path.write_bytes(part.inline_data.data)
                        
                        crop_and_resize(raw_path, final_path)
                        
                        print(f"Successfully generated Akali concept {idx} at: {final_path.name}", flush=True)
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
