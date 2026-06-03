import sys
import time
from pathlib import Path
from google import genai
from PIL import Image

ROOT = Path(r"C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a")
API_KEY_PATH = ROOT / "api_key.txt"
OUT_DIR = ROOT / "irelia_kda_final_v3"

STYLE_REF = Path(r"C:\Users\leric\Downloads\Generated Image May 23, 2026 - 8_15PM.jpg")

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
    
    print("Starting generation of 10 K/DA Irelia Concepts (Soft Elegance)...", flush=True)
    
    base_prompt = """You are a master 3D character artist for high-end League of Legends cinematics.
Input Image 1: STRICT ART STYLE REFERENCE. Perfectly replicate this 3D rendering art style. Notice the incredibly crisp, stylized 3D character rendering, flawless skin texture, and perfect studio-quality lighting. THIS IS THE EXACT ART STYLE YOU MUST USE.
CRITICAL NEGATIVE PROMPT: DO NOT copy the character's design from the reference image! DO NOT give her purple hair. DO NOT give her space buns. 

CREATE A BRAND NEW IMAGE FROM SCRATCH:
CHARACTER: Irelia from League of Legends. She MUST have her signature incredibly long, flowing dark hair, beautiful Ionian facial features, and her floating metallic Ionian TIARA on her forehead.
CRITICAL WEAPON DETAIL: She MUST have MULTIPLE LONG, SHARP METALLIC SWORDS/BLADES magically floating in the air behind her. 
STYLE: The exact high-end 3D CGI character render style of the reference image. Crisp, premium 3D.
OUTFIT: Soft, elegant, and chic high-fashion K/DA streetwear. She is wearing a delicate, stylish designer crop top. AVOID edgy tactical straps, heavy armor, or purely badass/aggressive looks. Think soft elegance, sheer fabrics, or chic modern K-pop fashion blending subtle dark purple and gold.
BACKGROUND/VIBE: A clean, realistic, high-end K/DA music stage or studio. CRITICAL: The background MUST look grounded and realistic. DO NOT make it look like chaotic, messy, or overly complex AI-generated art. Keep the background clean, elegant, and perfectly lit with a shallow depth of field.
EXPRESSION: Soft, confident, elegant, and radiant.

CRITICAL TEXT RULE: DO NOT put any text overlays or watermarks on the image itself. DO NOT write text on her clothing.

CRITICAL FRAMING:
- Aspect ratio is 5:7 vertical portrait framing (vertical fancam perspective).
- Position Irelia high up in the top-center of the image to leave room at the bottom for UI text.
"""
    
    scenarios = [
        "POSE: Doing a delicate 'heart cheek' pose, smiling softly into the camera.",
        "POSE: Looking over her shoulder with an elegant, soft smile. Her hair flows beautifully.",
        "POSE: A graceful 'ending fairy' shot, looking directly into the lens with soft, captivating charisma.",
        "POSE: Pointing playfully but gently at the camera, giving off an elegant idol energy.",
        "POSE: Leaning slightly forward, one hand gracefully resting near her collarbone. Soft stage lighting.",
        "POSE: A beautiful close-up of her smiling softly, her floating swords gleaming elegantly in the background.",
        "POSE: Doing a soft, graceful dance pose, her arms sweeping elegantly through the air.",
        "POSE: Standing tall but relaxed, smiling warmly at the fancam.",
        "POSE: A subtle wink with a gentle smile, exuding pure high-fashion idol charm.",
        "POSE: Both hands gently resting on her waist, looking incredibly chic and soft."
    ]
    
    total_images = 10
    for idx, specific_action in enumerate(scenarios, start=1):
        final_path = OUT_DIR / f"irelia_kda_soft_{idx:02d}.jpg"
        
        if final_path.exists():
            final_path.unlink()
            
        full_prompt = base_prompt + "\n" + specific_action
        
        max_attempts = 3
        backoff_sec = 6
        
        for attempt in range(1, max_attempts + 1):
            print(f"Generating K/DA Soft Concept {idx}/{total_images}...", flush=True)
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
                        raw_path = OUT_DIR / f"raw_kda_soft_{idx:02d}.{ext}"
                        raw_path.write_bytes(part.inline_data.data)
                        
                        crop_to_5x7(raw_path, final_path)
                        print(f"Successfully generated concept {idx} at: {final_path.name}", flush=True)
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
