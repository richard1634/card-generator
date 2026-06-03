import sys
import time
from pathlib import Path
from google import genai
from PIL import Image

ROOT = Path(r"C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a")
API_KEY_PATH = ROOT / "api_key.txt"
OUT_DIR = ROOT / "irelia_black_bikini"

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
    
    print("Starting generation of 5 Black Bikini Concepts...", flush=True)
    
    base_prompt = """You are a master 3D character artist for high-end League of Legends cinematics.
CREATE A BRAND NEW IMAGE FROM SCRATCH USING ONLY THIS TEXT PROMPT. DO NOT COPY ANY EXISTING PHOTOS.

CRITICAL CHARACTER LIKENESS: Irelia from League of Legends. She MUST have her signature incredibly long, flowing dark hair and beautiful Ionian facial features.
CRITICAL WEAPON DETAIL: She MUST have MULTIPLE LONG, SHARP METALLIC SWORDS/BLADES magically floating in the air behind her. 
STYLE: Extremely high-end 3D CGI cinematic character render. Flawless skin texture, perfect studio-quality lighting, crisp premium 3D graphics.
OUTFIT: A chic, minimalist black two-piece swimsuit (bikini). Pool Party theme.
BACKGROUND/VIBE: A beautiful, sunny, luxurious summer pool party resort. Bright blue water, bright sunlight, relaxing vacation atmosphere.
EXPRESSION: Confident, happy, and radiant.

CRITICAL TEXT RULE: DO NOT put any text overlays, watermarks, or logos anywhere in the image.

CRITICAL FRAMING:
- Aspect ratio is 5:7 vertical portrait framing.
- Position Irelia high up in the top-center of the image to leave room at the bottom for UI text.
"""
    
    scenarios = [
        "POSE: Doing a cute 'heart cheek' pose, smiling brilliantly into the camera. Beautiful sunny pool background.",
        "POSE: Mid-pose looking back over her shoulder with a confident smirk. Floating blades glowing in the sunlight behind her.",
        "POSE: Pointing playfully at the camera with one hand on her hip, enjoying the summer sun.",
        "POSE: Standing confidently at the edge of the pool, reaching one hand out toward the lens.",
        "POSE: Crossing her arms confidently, staring fiercely but with a slight smile at the camera."
    ]
    
    total_images = 5
    for idx, specific_action in enumerate(scenarios, start=1):
        final_path = OUT_DIR / f"irelia_bikini_{idx:02d}.jpg"
        
        if final_path.exists():
            final_path.unlink()
            
        full_prompt = base_prompt + "\n" + specific_action
        
        max_attempts = 3
        backoff_sec = 6
        
        for attempt in range(1, max_attempts + 1):
            print(f"Generating Black Bikini Concept {idx}/{total_images}...", flush=True)
            try:
                response = client.models.generate_content(
                    model="gemini-3-pro-image-preview",
                    contents=[full_prompt],
                )
                
                success = False
                for part in response.parts:
                    if part.inline_data:
                        mime = part.inline_data.mime_type or "image/jpeg"
                        ext = {"image/png": "png", "image/jpeg": "jpg", "image/webp": "webp"}.get(mime, "jpg")
                        raw_path = OUT_DIR / f"raw_bikini_{idx:02d}.{ext}"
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
