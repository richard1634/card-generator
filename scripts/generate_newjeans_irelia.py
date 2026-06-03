import sys
import time
from pathlib import Path
from google import genai
from PIL import Image

ROOT = Path(r"C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a")
API_KEY_PATH = ROOT / "api_key.txt"
OUT_DIR = ROOT / "irelia_newjeans_concepts"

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
    
    print("Starting generation of 10 NewJeans Inspired Concepts...", flush=True)
    
    base_prompt = """You are a master character artist and photographer.
Input Image 1: OUTFIT REFERENCE. You MUST use this exact "NewJeans OMG" fashion style for the character's clothing (e.g. the iconic bunny ears hat, baggy Y2K jeans, cute trendy tops, chunky sneakers).

CREATE A BRAND NEW IMAGE FROM SCRATCH:
CHARACTER: Irelia from League of Legends. Long flowing dark hair.
STYLE: Extremely realistic, high-end photography / cinematic realism. NO cartoonish shading.
WEAPON: She is NOT holding any weapons. Her multiple metallic blades are magically FLOATING in the air around her in a stylish way.

CRITICAL FRAMING:
- Aspect ratio is 5:7 vertical framing.
- You MUST position Irelia high up in the top-center of the image. She must fill the general top area of the artwork for card display, giving plenty of room at the bottom for UI text.
"""

    # 5 Selfie variations
    selfie_prompts = [
        "ACTION: Taking a cute mirror selfie holding a smartphone. She is making a trendy K-pop peace sign pose. BACKGROUND: A brightly lit, stylish dressing room.",
        "ACTION: Taking a high-angle selfie holding a smartphone. She is winking playfully. BACKGROUND: A sunny urban street.",
        "ACTION: Holding her phone up for a selfie with a cool, confident expression. Her floating blades are arranged like wings behind her. BACKGROUND: A neon-lit arcade.",
        "ACTION: A candid selfie-style shot. She is throwing up a trendy heart-cheek pose. BACKGROUND: A blurred out cozy cafe.",
        "ACTION: Taking a wide-angle mirror selfie in a dance practice room. She looks relaxed and stylish. Floating blades subtly hovering in the background."
    ]
    
    # 5 Fancam variations
    fancam_prompts = [
        "ACTION: A 'fancam' style shot of her performing a dynamic K-pop dance move on stage. She is pointing at the camera confidently. BACKGROUND: A concert stage with bright spotlights and bokeh.",
        "ACTION: A live performance 'fancam' shot. She is mid-spin in a dance routine, looking directly into the lens. Her blades orbit her beautifully. BACKGROUND: A crowded music show stage.",
        "ACTION: A close-up 'fancam' shot capturing her intense, charismatic expression at the end of a dance routine. BACKGROUND: Laser stage lights and falling confetti.",
        "ACTION: A street-performance style shot. She is doing a sharp hip-hop dance pose. BACKGROUND: A bustling neon city street at night.",
        "ACTION: A dynamic 'fancam' shot. She is leaping slightly in a cute choreography move. Her floating blades form a halo around her. BACKGROUND: A vibrant, colorful music video set."
    ]
    
    all_prompts = selfie_prompts + fancam_prompts
    
    for idx, specific_action in enumerate(all_prompts, start=1):
        final_path = OUT_DIR / f"irelia_newjeans_{idx:02d}.jpg"
        if final_path.exists():
            final_path.unlink()
            
        full_prompt = base_prompt + "\n" + specific_action
        
        max_attempts = 3
        backoff_sec = 6
        
        for attempt in range(1, max_attempts + 1):
            category = "Selfie" if idx <= 5 else "Fancam"
            print(f"Generating {category} Concept {idx}/10...", flush=True)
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
                        raw_path = OUT_DIR / f"raw_newjeans_{idx:02d}.{ext}"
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
