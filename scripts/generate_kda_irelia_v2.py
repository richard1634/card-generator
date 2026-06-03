import sys
import time
from pathlib import Path
from google import genai
from PIL import Image

ROOT = Path(r"C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a")
API_KEY_PATH = ROOT / "api_key.txt"
OUT_DIR = ROOT / "irelia_kda_final_v2"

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
    
    print("Starting generation of 10 K/DA Irelia Concepts (Crop Tops)...", flush=True)
    
    base_prompt = """You are a master 3D character artist for high-end League of Legends cinematics.
Input Image 1: STRICT ART STYLE REFERENCE. Perfectly replicate this 3D rendering art style. Notice the incredibly crisp, stylized 3D character rendering, flawless skin texture, and perfect studio-quality lighting. THIS IS THE EXACT ART STYLE YOU MUST USE.
CRITICAL NEGATIVE PROMPT: DO NOT copy the character's design from the reference image! DO NOT give her purple hair. DO NOT give her space buns. 

CREATE A BRAND NEW IMAGE FROM SCRATCH:
CHARACTER: Irelia from League of Legends. She MUST have her signature incredibly long, flowing dark hair, beautiful Ionian facial features, and her floating metallic Ionian TIARA on her forehead.
CRITICAL WEAPON DETAIL: She MUST have MULTIPLE LONG, SHARP METALLIC SWORDS/BLADES magically floating in the air behind her. DO NOT give her Kai'Sa's floating shoulder pods or cannons. She must have sharp floating swords/blades.
STYLE: The exact high-end 3D CGI character render style of the reference image. Crisp, premium 3D (like a K/DA music video). 
BACKGROUND/VIBE: A sleek K/DA music video stage. Mature, fierce K/DA color palette (dark purple, gold, black, neon magenta, crystal blue). Stage background screens are fine.
EXPRESSION: Confident, fierce, but still happy and radiant like a top-tier K-pop idol performing.

CRITICAL TEXT RULE: DO NOT put any text overlays or watermarks on the image itself. DO NOT write text on her clothing. Background stage screen text is acceptable, but absolutely NO text overlay on the art.

CRITICAL FRAMING:
- Aspect ratio is 5:7 vertical portrait framing (vertical fancam perspective).
- Position Irelia high up in the top-center of the image to leave room at the bottom for UI text.
"""
    
    sexy_outfit = "OUTFIT: A chic, sexy K/DA high-fashion streetwear outfit. She is wearing a stylish, revealing designer crop top with sleek dark pants/skirt, blending black, gold, and dark purple crystal textures."
    badass_outfit = "OUTFIT: A fierce, badass K/DA combat-ready stage outfit. She is wearing an edgy, tactical designer crop top with cool harnesses, straps, and sleek dark pants, blending black, gold, and dark purple crystal textures."

    scenarios = [
        ("sexy_01", f"{sexy_outfit}\nPOSE: Doing a confident 'heart cheek' pose, smiling brilliantly into the camera."),
        ("sexy_02", f"{sexy_outfit}\nPOSE: Mid-dance choreography, looking back over her shoulder with a confident smirk."),
        ("sexy_03", f"{sexy_outfit}\nPOSE: A classic 'ending fairy' shot, looking directly into the lens with intense charisma."),
        ("sexy_04", f"{sexy_outfit}\nPOSE: Pointing playfully at the camera with one hand on her hip."),
        ("sexy_05", f"{sexy_outfit}\nPOSE: Leaning slightly forward, reaching one hand out toward the lens. Her long swords glow beautifully."),
        ("badass_01", f"{badass_outfit}\nPOSE: Crossing her arms confidently, staring fiercely but with a slight smile at the camera."),
        ("badass_02", f"{badass_outfit}\nPOSE: Dynamic combat-dance stance, one hand sweeping down as her floating swords fan out behind her."),
        ("badass_03", f"{badass_outfit}\nPOSE: Pointing aggressively but playfully at the camera, giving off intense badass idol energy."),
        ("badass_04", f"{badass_outfit}\nPOSE: Looking over her shoulder during a sharp spin, her hair and swords trailing behind her."),
        ("badass_05", f"{badass_outfit}\nPOSE: Standing tall with her hands on her hips, radiating immense power and stage presence.")
    ]
    
    total_images = 10
    for idx, (name, specific_action) in enumerate(scenarios, start=1):
        final_path = OUT_DIR / f"irelia_kda_{name}.jpg"
        
        if final_path.exists():
            final_path.unlink()
            
        full_prompt = base_prompt + "\n" + specific_action
        
        max_attempts = 3
        backoff_sec = 6
        
        for attempt in range(1, max_attempts + 1):
            print(f"Generating K/DA Concept {idx}/{total_images}...", flush=True)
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
                        raw_path = OUT_DIR / f"raw_kda_{name}.{ext}"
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
