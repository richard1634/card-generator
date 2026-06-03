import sys
import time
from pathlib import Path
from google import genai
from PIL import Image

ROOT = Path(r"C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a")
API_KEY_PATH = ROOT / "api_key.txt"
OUT_DIR = ROOT / "akali_newjeans_concept_07"
REF_IMG = ROOT / "akali_newjeans_concept_02" / "akali_concept_02_05.jpg"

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
    
    print("Starting generation of 5 Akali Edits (Sparse Silly Akali Doodles, Pure Res)...", flush=True)
    
    prompt = """You are a master 3D character artist for high-end League of Legends cinematics. Create an ultra-premium, masterpiece 4K portrait of K/DA Akali.

Input Image 1: EXACT COMPOSITION, POSE, CHARACTER, AND OUTFIT REFERENCE. You MUST recreate this exact beautiful image perfectly.

Apply the following CRITICAL EDITS to Image 1:

1. REMOVE THE NECK MASK: Completely remove the black mask/scarf hanging around her neck. Her neck and collarbone should be fully visible, natural, and beautiful, matching the realistic skin texture of her face.
2. ADD FLOPPY GRAY BUNNY EARS: Add thick, soft, LIGHT-GRAY floppy bunny ears (like sweatshirt material) attached to her hat. The bunny ears MUST FLOP DOWNWARDS on the sides of her head in a trendy, relaxed way. 
3. SPARSE SILLY AKALI DOODLES ON HAT: Her hat should be a distressed light-blue denim beanie or baseball cap. Draw a FEW, SPARSE, minimalist black Sharpie-style doodles on the hat. The doodles should be silly and inspired by Akali from League of Legends (for example: a tiny bowl of ramen, a silly little kunai dagger, or a cute little ninja mask). Keep the drawings minimal and spread out, do NOT cover the whole hat. Do NOT put doodles on her face, ONLY on the hat.

PRESERVE EVERYTHING ELSE: You MUST perfectly preserve everything else about the image. Keep her exact beautiful hyper-realistic face, the pop-star face mic, the white 'K/DA' distressed crop top, her baggy pants, and her highly realistic shiny daggers (kama and kunai). Change nothing else about her pose, expression, or the neon urban stage background.

STYLE: Premium, flawless high-end 3D CGI cinematic character render style with perfect studio-quality lighting, extreme realism, ultra-detailed textures, and deep contrast.

CRITICAL NEGATIVE PROMPT: DO NOT put any text overlays or watermarks on the art itself. NO mask on her neck. Do not put sharpie on her skin. Do not clutter the hat with too many drawings.
"""
    
    total_images = 5
    for idx in range(1, total_images + 1):
        final_path = OUT_DIR / f"akali_concept_07_{idx:02d}.jpg"
        
        if final_path.exists():
            final_path.unlink()
            
        max_attempts = 3
        backoff_sec = 6
        
        for attempt in range(1, max_attempts + 1):
            print(f"Generating Edited Akali Concept {idx}/{total_images}...", flush=True)
            try:
                response = client.models.generate_content(
                    model="gemini-3-pro-image-preview",
                    contents=[prompt, ref_image]
                )
                
                success = False
                for part in response.parts:
                    if part.inline_data:
                        raw_path = OUT_DIR / f"raw_akali_07_{idx:02d}.jpg"
                        raw_path.write_bytes(part.inline_data.data)
                        
                        # Pure crop to 5:7 without any resizing stretch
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
                            
                        im.save(final_path, quality=100, subsampling=0)
                        
                        print(f"Successfully generated pure native Akali concept {idx} at: {final_path.name}", flush=True)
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
