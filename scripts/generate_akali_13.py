import sys
import time
from pathlib import Path
from google import genai
from PIL import Image

ROOT = Path(r"C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a")
API_KEY_PATH = ROOT / "api_key.txt"
OUT_DIR = ROOT / "akali_newjeans_concept_13"
REF_IMG = ROOT / "akali_newjeans_concept_11" / "akali_concept_11_02.jpg"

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
    
    print("Starting generation of 3 Akali Edits (Pink Bunny on Shirt, Pure Res)...", flush=True)
    
    prompt = """You are a master 3D character artist for high-end League of Legends cinematics. Create an ultra-premium, masterpiece 4K portrait of K/DA Akali.

Input Image 1: EXACT COMPOSITION, POSE, CHARACTER, AND OUTFIT REFERENCE. You MUST recreate this exact beautiful image perfectly.

Apply the following CRITICAL EDITS to Image 1:

1. EDIT CROP TOP (HAND-DRAWN PINK BUNNY): Completely remove the 'K/DA' text from her white crop top. Instead, draw a simple, cute, amateur hand-drawn bunny on the shirt using a PINK marker. The drawing should look like a cute DIY project (un-skilled and simple, just a cute pink cartoon bunny doodle).

PRESERVE EVERYTHING ELSE: You MUST perfectly preserve everything else about the image. Keep her exact beautiful hyper-realistic face, her exact pose, the pop-star face mic, the distressed denim hat with floppy bunny ears, the blue pants with doodles, the white belt with the blue cloud-graffiti 'KDA' buckle, the thin pink backpack straps, her sleek Y2K fingerless gloves, and her highly realistic shiny daggers (kama and kunai). Change nothing else about the neon urban stage background.

STYLE: Premium, flawless high-end 3D CGI cinematic character render style with perfect studio-quality lighting, extreme realism, ultra-detailed textures, and deep contrast.

CRITICAL NEGATIVE PROMPT: DO NOT put any text overlays or watermarks on the art itself. DO NOT put the letters K/DA on the crop top.
"""
    
    total_images = 3
    for idx in range(1, total_images + 1):
        final_path = OUT_DIR / f"akali_concept_13_{idx:02d}.jpg"
        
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
                        raw_path = OUT_DIR / f"raw_akali_13_{idx:02d}.jpg"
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
