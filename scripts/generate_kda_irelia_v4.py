import sys
import time
from pathlib import Path
from google import genai
from PIL import Image

ROOT = Path(r"C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a")
API_KEY_PATH = ROOT / "api_key.txt"
OUT_DIR = ROOT / "irelia_kda_final_v4"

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
    
    print("Starting generation of 15 K/DA Irelia Concepts (Bunny Hats & Soft Elegance)...", flush=True)
    
    base_prompt = """You are a master 3D character artist for high-end League of Legends cinematics.
Input Image 1: STRICT ART STYLE REFERENCE. Perfectly replicate this 3D rendering art style. Notice the incredibly crisp, stylized 3D character rendering, flawless skin texture, and perfect studio-quality lighting. THIS IS THE EXACT ART STYLE YOU MUST USE.
CRITICAL NEGATIVE PROMPT: DO NOT copy the character's design from the reference image! DO NOT give her purple hair. DO NOT give her space buns. 

CREATE A BRAND NEW IMAGE FROM SCRATCH:
CHARACTER: Irelia from League of Legends. She MUST have her signature incredibly long, flowing dark hair, beautiful Ionian facial features, and her floating metallic Ionian TIARA on her forehead (if she is not wearing a hat).
CRITICAL WEAPON DETAIL: She MUST have MULTIPLE LONG, SHARP METALLIC SWORDS magically floating in the air behind her. 
STYLE: The exact high-end 3D CGI character render style of the reference image. Crisp, premium 3D.
BACKGROUND/VIBE: A clean, realistic, high-end music stage or studio. CRITICAL: The background MUST look grounded and realistic. DO NOT make it look like chaotic AI art. Keep it elegant and perfectly lit. Add SUBTLE K/DA branding (diamond shapes, geometric crystal motifs, subtle neon magenta/gold) in the background screens or outfit details.
EXPRESSION: Soft, confident, elegant, and radiantly cute.

CRITICAL TEXT RULE: DO NOT put any text overlays or watermarks on the image itself. DO NOT write text on her clothing.

CRITICAL FRAMING:
- Aspect ratio is 5:7 vertical portrait framing.
- Position Irelia high up in the top-center of the image to leave room at the bottom for UI text.
"""
    
    newjeans_outfit = "OUTFIT: Cute, trendy Y2K 'NewJeans' inspired streetwear. She is wearing a cute blue denim hat with bunny ears. She is wearing a stylish, oversized crop top and baggy jeans. Subtle K/DA crystal details on her accessories."
    soft_kda_outfit = "OUTFIT: Soft, elegant, and chic high-fashion K/DA streetwear. She is wearing a delicate, stylish designer crop top blending sheer fabrics and dark purple/gold colors. Subtle K/DA diamond details."

    scenarios = [
        # 7 NewJeans Bunny Hat Concepts
        ("bunny_01", f"{newjeans_outfit}\nPOSE: Doing a cute 'heart cheek' pose, smiling brilliantly into the camera."),
        ("bunny_02", f"{newjeans_outfit}\nPOSE: Leaning forward playfully, pointing at the camera lens with a huge, cute smile."),
        ("bunny_03", f"{newjeans_outfit}\nPOSE: A classic 'ending fairy' shot, doing a peace sign near her eye and winking."),
        ("bunny_04", f"{newjeans_outfit}\nPOSE: Looking over her shoulder during a dance move, her bunny hat ears flopping slightly. Floating swords behind her."),
        ("bunny_05", f"{newjeans_outfit}\nPOSE: Both hands resting softly on her cheeks in an adorable surprised idol expression."),
        ("bunny_06", f"{newjeans_outfit}\nPOSE: Doing a confident hip-hop dance pose, smiling brightly. Subtle K/DA diamonds on the stage screen behind her."),
        ("bunny_07", f"{newjeans_outfit}\nPOSE: Blowing a cute kiss toward the fancam lens, extremely happy and radiant."),
        
        # 8 Soft K/DA Elegance Concepts
        ("soft_01", f"{soft_kda_outfit}\nPOSE: Looking over her shoulder with an elegant, soft smile. Her hair flows beautifully."),
        ("soft_02", f"{soft_kda_outfit}\nPOSE: A graceful 'ending fairy' shot, looking directly into the lens with soft, captivating charisma."),
        ("soft_03", f"{soft_kda_outfit}\nPOSE: Pointing playfully but gently at the camera, giving off an elegant idol energy."),
        ("soft_04", f"{soft_kda_outfit}\nPOSE: Leaning slightly forward, one hand gracefully resting near her collarbone. Soft stage lighting."),
        ("soft_05", f"{soft_kda_outfit}\nPOSE: Doing a delicate 'heart cheek' pose, smiling softly into the camera."),
        ("soft_06", f"{soft_kda_outfit}\nPOSE: Standing tall but relaxed, her arms sweeping elegantly through the air. Sharp swords floating in a perfect arc."),
        ("soft_07", f"{soft_kda_outfit}\nPOSE: A subtle wink with a gentle smile, exuding pure high-fashion idol charm."),
        ("soft_08", f"{soft_kda_outfit}\nPOSE: Both hands gently resting on her waist, looking incredibly chic and soft, bathed in warm stage lights.")
    ]
    
    total_images = len(scenarios)
    for idx, (name, specific_action) in enumerate(scenarios, start=1):
        final_path = OUT_DIR / f"irelia_v4_{name}.jpg"
        
        if final_path.exists():
            final_path.unlink()
            
        full_prompt = base_prompt + "\n" + specific_action
        
        max_attempts = 3
        backoff_sec = 6
        
        for attempt in range(1, max_attempts + 1):
            print(f"Generating Concept {idx}/{total_images}...", flush=True)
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
                        raw_path = OUT_DIR / f"raw_v4_{name}.{ext}"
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
