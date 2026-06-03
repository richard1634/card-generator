import sys
import time
from pathlib import Path
from google import genai
from PIL import Image

ROOT = Path(r"C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a")
API_KEY_PATH = ROOT / "api_key.txt"
OUT_DIR = ROOT / "irelia_inkigayo_concepts"

# The new specific Inkigayo reference image
REFERENCE_IMG = Path(r"C:\Users\leric\Downloads\230115-NewJeans-Minji-OMG-at-Inkigayo-documents-1.jpeg")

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
        ref_img = Image.open(REFERENCE_IMG).convert("RGB")
    except Exception as e:
        print(f"ERROR loading reference image: {e}")
        return 1
    
    print("Starting generation of 5 Inkigayo Vibe Concepts...", flush=True)
    
    base_prompt = """You are a master character artist and photographer.
Input Image 1: VIBE, OUTFIT, AND BACKGROUND REFERENCE. You MUST analyze this reference image and meticulously copy its bright, joyful, and incredibly cute K-pop music show (Inkigayo) vibe. Copy the exact style of the outfit she is wearing, the exact aesthetic of the colorful stage background, and the extremely happy and cute facial expression.

CREATE A BRAND NEW IMAGE FROM SCRATCH:
CHARACTER: Irelia from League of Legends. She must have her signature long flowing dark hair and beautiful Ionian facial features, but rendered in this bright, cheerful, real-life K-pop idol style.
EXPRESSION: Extremely happy, bright, cute, and joyful. She is having the time of her life performing. Soft, pretty idol makeup.
BACKGROUND: A bright, colorful K-pop music show stage perfectly matching the vibe of the reference image.
WEAPON: She is NOT holding weapons. Her signature metallic blades are magically FLOATING in the air behind her, acting like beautiful, shiny stage props that match the bright performance aesthetic.

CRITICAL FRAMING:
- Aspect ratio is 5:7 vertical portrait framing.
- You MUST position Irelia high up in the top-center of the image to leave room at the bottom for UI text.
"""
    
    scenarios = [
        "ACTION: A mid-performance 'fancam' shot. She is doing a cute choreography move and smiling brightly at the camera.",
        "ACTION: A classic 'ending fairy' shot. She is breathing slightly heavy after a dance, looking directly into the lens with a huge, joyful smile and a cute wink.",
        "ACTION: Reaching out playfully toward the camera lens while performing on the brightly lit stage. Her floating blades frame her beautifully.",
        "ACTION: Doing a cute 'heart cheek' pose during the performance, looking incredibly happy and radiant.",
        "ACTION: A dynamic dance pose on the colorful stage, laughing naturally and looking genuinely joyful."
    ]
    
    for idx, specific_action in enumerate(scenarios, start=1):
        final_path = OUT_DIR / f"irelia_inkigayo_{idx:02d}.jpg"
        if final_path.exists():
            final_path.unlink()
            
        full_prompt = base_prompt + "\n" + specific_action
        
        max_attempts = 3
        backoff_sec = 6
        
        for attempt in range(1, max_attempts + 1):
            print(f"Generating Inkigayo Concept {idx}/5...", flush=True)
            try:
                response = client.models.generate_content(
                    model="gemini-3-pro-image-preview",
                    contents=[full_prompt, ref_img],
                )
                
                success = False
                for part in response.parts:
                    if part.inline_data:
                        mime = part.inline_data.mime_type or "image/jpeg"
                        ext = {"image/png": "png", "image/jpeg": "jpg", "image/webp": "webp"}.get(mime, "jpg")
                        raw_path = OUT_DIR / f"raw_inkigayo_{idx:02d}.{ext}"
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
