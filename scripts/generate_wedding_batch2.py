import sys
import time
import random
from pathlib import Path
from google import genai
from PIL import Image

ROOT = Path(r"C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a")
API_KEY_PATH = ROOT / "api_key.txt"
OUT_DIR = ROOT / "wedding_outputs_2"

CARD_SIZE = (745, 1043) # 5:7 ratio

VARIANTS = [
    "A classic Pokémon anime style wedding. Full art Pokémon card. An Asian couple, a man and a woman, dressed in elegant white wedding attire (a tailored suit and a beautiful wedding dress), walking down the aisle together side-by-side as a 'Tag Team'. Joyful, celebratory atmosphere with Swablu and Togepi throwing flower petals. Highly detailed.",
    "The 'Just Married' Journey. Cinematic anime style full art Pokémon card. An Asian couple standing confidently together in dynamic Tag Team poses next to a bicycle with 'Just Married' cans trailing behind. They are tossing a single Poké Ball into the air that forms a glowing heart shape. Vibrant colors, adventurous and romantic vibe.",
    "A breathtaking sunset over a peaceful lake. Full art Tag Team Pokémon card illustration. The Asian couple is standing on a scenic bridge holding hands, perfectly synced as a team. Floating glowing heart particles in the air, and Luvdiscs swimming in the water below. Serene, premium, romantic."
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

    im = im.resize(CARD_SIZE, Image.Resampling.LANCZOS)
    im.save(target_path, quality=95)
    return target_path

def main():
    OUT_DIR.mkdir(exist_ok=True, parents=True)
    
    if not API_KEY_PATH.exists():
        print(f"ERROR: API key file not found at {API_KEY_PATH}", flush=True)
        return 1
        
    api_key = API_KEY_PATH.read_text(encoding="utf-8").strip()
    client = genai.Client(api_key=api_key)
    
    print("Starting batch generation of 3 new Wedding concepts...", flush=True)
    
    for i, prompt in enumerate(VARIANTS):
        idx = i + 1
        final_path = OUT_DIR / f"new_wedding_concept_{idx:02d}.jpg"
        if final_path.exists():
            final_path.unlink()
            
        max_attempts = 3
        backoff_sec = 6
        
        for attempt in range(1, max_attempts + 1):
            print(f"Generating New Wedding Concept {idx}/3...", flush=True)
            try:
                response = client.models.generate_content(
                    model="gemini-3-pro-image-preview",
                    contents=[prompt],
                )
                
                success = False
                for part in response.parts:
                    if part.inline_data:
                        mime = part.inline_data.mime_type or "image/jpeg"
                        ext = {"image/png": "png", "image/jpeg": "jpg", "image/webp": "webp"}.get(mime, "jpg")
                        raw_path = OUT_DIR / f"raw_concept_{idx:02d}.{ext}"
                        raw_path.write_bytes(part.inline_data.data)
                        
                        crop_to_5x7(raw_path, final_path)
                        print(f"Successfully generated and cropped concept {idx} at: {final_path.name}", flush=True)
                        success = True
                        break
                        
                if success:
                    if idx < 3:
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
