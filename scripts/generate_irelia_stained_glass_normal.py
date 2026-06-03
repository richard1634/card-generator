import sys
import time
from pathlib import Path
from google import genai
from PIL import Image

ROOT = Path(r"C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a")
API_KEY_PATH = ROOT / "api_key.txt"
OUT_DIR = ROOT / "irelia_normal_true_glass_4k"

# References
BASE_REF = Path(r"C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a\irelia_quiet_grace_4k_final\irelia_quiet_grace_4k_05.jpg")

# 4K resolution at 5:7 aspect ratio
CARD_SIZE = (2857, 4000) 

# 5 normal, natural stained glass designs
STYLES = [
    ("Classic Arch Window", "A normal, standard arched stained glass window with a traditional mix of gentle curves and intersecting lead lines, using soft pastel colors."),
    ("Traditional Rose Elements", "A normal stained glass design incorporating elements of a classic circular rose window, using natural traditional glass shapes and pastel tones."),
    ("Standard Gothic Window", "A normal, traditional gothic-style stained glass window with vertical mullions and simple curving tracery at the top, colored in soft pastels."),
    ("Classic Art Deco Glass", "A normal stained glass window featuring traditional, elegant Art Deco geometry, with long vertical lines and graceful curves in pastel shades."),
    ("Traditional Mosaic Glass", "A standard, natural stained glass window composed of a beautiful mosaic of small and medium organic shapes and curves typical of real stained glass, all in pastel hues.")
]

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

    # High-quality Lanczos upscaling to 4K
    im = im.resize(CARD_SIZE, Image.Resampling.LANCZOS)
    im.save(target_path, quality=100)
    return target_path

def main():
    OUT_DIR.mkdir(exist_ok=True, parents=True)
    
    if not API_KEY_PATH.exists():
        print(f"ERROR: API key file not found", flush=True)
        return 1
        
    api_key = API_KEY_PATH.read_text(encoding="utf-8").strip()
    client = genai.Client(api_key=api_key)
    
    base_img = Image.open(BASE_REF).convert("RGB")
    
    print("Starting generation of 5 Normal Stained Glass Concepts at 4K...", flush=True)
    
    for idx, (name, bg_desc) in enumerate(STYLES, start=1):
        prefix = name.lower().replace(" ", "_")
        final_path = OUT_DIR / f"irelia_4k_normal_glass_{idx:02d}_{prefix}.jpg"
        if final_path.exists():
            final_path.unlink()
            
        full_prompt = f"""You are a master photo editor and stained glass artisan. Output at absolute maximum 4K resolution.
Input Image 1: BASE ARTWORK. This is the exact artwork image you must use.

CRITICAL INSTRUCTIONS:
- PERFECTLY maintain the character (Irelia), her exact pose, art style, expression, and framing from Input Image 1. DO NOT alter the character.
- THE ONLY CHANGE: Replace the background behind her with this specific NORMAL, AUTHENTIC STAINED GLASS design: {bg_desc}
- The shapes MUST be the natural, traditional shapes found in any standard, real-world stained glass window (a mix of organic curves and geometric panes). Use soft pastel colors. 
- The background MUST look like genuine, physical stained glass: thick dark lead lines separating translucent colored glass shards. No specific recognizable animals or objects, just normal, traditional stained glass layout.
- IMPORTANT: The entire stained glass pattern MUST completely dissolve and fade into a clean, empty white background at the bottom of the image, exactly like the original base image.
- Aspect ratio: 5:7 vertical framing."""
        
        max_attempts = 3
        backoff_sec = 6
        
        for attempt in range(1, max_attempts + 1):
            print(f"Generating 4K Concept {idx}/5 ({name})...", flush=True)
            try:
                response = client.models.generate_content(
                    model="gemini-3-pro-image-preview",
                    contents=[full_prompt, base_img],
                )
                
                success = False
                for part in response.parts:
                    if part.inline_data:
                        mime = part.inline_data.mime_type or "image/jpeg"
                        ext = {"image/png": "png", "image/jpeg": "jpg", "image/webp": "webp"}.get(mime, "jpg")
                        raw_path = OUT_DIR / f"raw_4k_normal_glass_{idx:02d}.{ext}"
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
