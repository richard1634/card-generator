import sys
import time
from pathlib import Path
from google import genai
from PIL import Image

ROOT = Path(r"C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a")
API_KEY_PATH = ROOT / "api_key.txt"
OUT_DIR = ROOT / "irelia_happy_clean_fighter_concepts"

# Reverting to the premium concept 03 anchor that drove the first idol_fighter batch
STYLE_REF = Path(r"C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a\irelia_premium_kpop_concepts\raw_premium_03.jpg")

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
        style_img = Image.open(STYLE_REF).convert("RGB")
    except Exception as e:
        print(f"ERROR loading reference image: {e}")
        return 1
    
    print("Starting generation of 10 Happy Clean Fighter Concepts...", flush=True)
    
    base_prompt = """You are a visionary character artist and art director.
Input Image 1: STYLE AND OUTFIT REFERENCE. You MUST use the exact same premium art style (a beautiful, slightly softer blend of high-end 3D animation and realism) and the same Y2K NewJeans-style fashion outfit as this image. 

CREATE A BRAND NEW IMAGE FROM SCRATCH:
CHARACTER: Irelia from League of Legends (long dark flowing hair, beautiful Ionian features).
CRITICAL FACIAL EXPRESSION: She must have a HAPPY, bright, cheerful expression! Do NOT make her look mad, angry, or overly fierce. She should have a beautiful, genuine smile.
CRITICAL MAKEUP: Use much LESS eyeliner. Give her softer, lighter, and more natural makeup.
WEAPON: Her signature metallic blades are magically FLOATING in the air around her, acting as beautiful stage props or a regal aura rather than aggressive weapons.

BACKGROUND/ENVIRONMENT: Clean, elegant, and bright environments. DO NOT use cyberpunk, neon alleys, or dark gritty elements.

CRITICAL FRAMING:
- Aspect ratio is 5:7 vertical portrait framing.
- You MUST position Irelia high up in the top-center of the image to leave room at the bottom for UI text.
"""
    
    scenarios = [
        "SCENARIO: Standing confidently in a bright, sunlit modern dance studio. She is smiling warmly at the camera. Her blades float gently around her like elegant dancers.",
        "SCENARIO: A gorgeous high-fashion shoot in a completely white, softly lit studio. She is laughing naturally. Her blades form a beautiful symmetrical halo behind her.",
        "SCENARIO: Performing on a massive stadium stage during the daytime. Bright sunlight and pastel confetti. She is giving a cheerful K-pop idol smile. Her blades are part of the bright choreography.",
        "SCENARIO: Sitting elegantly on the steps of a grand, classical marble building under a clear blue sky. Soft, natural makeup. She looks incredibly happy and relaxed.",
        "SCENARIO: A close-up portrait in a lush, bright botanical garden. She is smiling sweetly. Her floating blades are reflecting the bright sunlight, framing her face perfectly.",
        "SCENARIO: Walking down a clean, sunny, high-end shopping street. A candid paparazzi-style shot where she is looking over her shoulder with a big, bright smile.",
        "SCENARIO: Inside a beautiful, traditional wooden dojo with sliding doors open to a bright, sunny garden. She is practicing a very graceful, dance-like kata and smiling.",
        "SCENARIO: On a vibrant music video set filled with pastel colors and bright lighting. She is doing a cute K-pop pose and smiling brightly. Her blades are glowing softly.",
        "SCENARIO: A dynamic mid-air leap on a brightly lit concert stage. She looks joyous and free, like she is dancing. Her blades trail behind her elegantly.",
        "SCENARIO: A relaxed, intimate portrait on a sunny balcony overlooking a bright city skyline. She is leaning on the railing, smiling softly with natural, minimal makeup."
    ]
    
    for idx, specific_action in enumerate(scenarios, start=1):
        final_path = OUT_DIR / f"irelia_happy_fighter_{idx:02d}.jpg"
        if final_path.exists():
            final_path.unlink()
            
        full_prompt = base_prompt + "\n" + specific_action
        
        max_attempts = 3
        backoff_sec = 6
        
        for attempt in range(1, max_attempts + 1):
            print(f"Generating Concept {idx}/10...", flush=True)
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
                        raw_path = OUT_DIR / f"raw_happy_fighter_{idx:02d}.{ext}"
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
