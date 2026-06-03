import sys
import time
from pathlib import Path
from google import genai
from PIL import Image

ROOT = Path(r"C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a")
API_KEY_PATH = ROOT / "api_key.txt"
OUT_DIR = ROOT / "irelia_newjeans_selfie_v2_concepts"

OUTFIT_REF = Path(r"C:\Users\leric\Downloads\5fc5f206e8767cb26a346032ae10313b.jpg")

CARD_SIZE = (745, 1043) # 5:7 ratio, 1K drafts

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
    
    try:
        outfit_img = Image.open(OUTFIT_REF).convert("RGB")
    except Exception as e:
        print(f"ERROR loading reference image: {e}")
        return 1
    
    print("Starting generation of 10 Realistic NewJeans Selfie Concepts...", flush=True)
    
    base_prompt = """You are a master photographer and character artist.
Input Image 1: OUTFIT REFERENCE. You MUST use this Y2K "NewJeans OMG" fashion style for the character's clothing (e.g. bunny ears hat, baggy jeans, trendy tops). Vary the outfit slightly in each generation but keep the exact same Y2K fashion vibe.

CREATE A BRAND NEW IMAGE FROM SCRATCH:
CHARACTER: Irelia from League of Legends. She MUST look specifically like Irelia (very long flowing dark hair, sharp beautiful Ionian facial features, fierce expression).
STYLE: High-end, hyper-realistic photography. It should look like a real, extremely high-quality photo of a real person (cosplayer/model). DO NOT make it cartoony, 3D, or heavily stylized. 
WEAPON: She is NOT holding any weapons. Her signature metallic blades are magically FLOATING in the air behind her, acting as a realistic background element to her selfie.

ACTION: Taking a cute mirror selfie holding a smartphone. 
CRITICAL COMPOSITION: She is standing in front of a massive, perfectly centered mirror. The mirror takes up the entire background. The composition is highly symmetrical.

CRITICAL FRAMING:
- Aspect ratio is 5:7 vertical framing.
- You MUST position Irelia high up in the top-center of the image. She must fill the general top area of the artwork for card display, giving plenty of room at the bottom for UI text.
"""
    
    for idx in range(1, 11):
        final_path = OUT_DIR / f"irelia_realistic_selfie_{idx:02d}.jpg"
        if final_path.exists():
            final_path.unlink()
            
        full_prompt = base_prompt + f"\nVariation instruction for concept {idx}: Tweak the pose and Y2K outfit slightly to make it unique, but ensure the massive centered mirror, photorealistic style, and floating blades are prominent."
        
        max_attempts = 3
        backoff_sec = 6
        
        for attempt in range(1, max_attempts + 1):
            print(f"Generating Realistic Selfie Concept {idx}/10...", flush=True)
            try:
                response = client.models.generate_content(
                    model="gemini-3-pro-image-preview",
                    contents=[full_prompt, outfit_img],
                )
                
                success = False
                for part in response.parts:
                    if part.inline_data:
                        mime = part.inline_data.mime_type or "image/jpeg"
                        ext = {"image/png": "png", "image/jpeg": "jpg", "image/webp": "webp"}.get(mime, "jpg")
                        raw_path = OUT_DIR / f"raw_realistic_selfie_{idx:02d}.{ext}"
                        raw_path.write_bytes(part.inline_data.data)
                        
                        crop_to_5x7(raw_path, final_path)
                        print(f"Successfully generated concept {idx} at: {final_path.name}", flush=True)
                        success = True
                        break
                        
                if success:
                    if idx < 10:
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
