import sys
import time
from pathlib import Path
from google import genai
from PIL import Image

ROOT = Path(r"C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a")
API_KEY_PATH = ROOT / "api_key.txt"
OUT_DIR = ROOT / "wedding_outputs_4"

REF_IMG_PATH = Path(r"C:\Users\leric\.gemini\antigravity\brain\17ff59c8-8086-4ed2-a8d5-710a94ba2657\media__1779496204298.jpg")
CARD_SIZE = (745, 1043) # Exact 5:7 ratio

BASE_PROMPT = """Input Image 1 is a reference photo of an Asian couple.
TASK: Create a breathtaking 'Full-Art Pokémon Card' illustration. 

CRITICAL QUALITY INSTRUCTIONS (AVOID AI LOOK):
- This artwork must NOT look like a generic AI generation. It must look like a meticulously hand-drawn, professional masterpiece by a veteran 2D illustrator.
- The outfits must be logically constructed, structurally sound, and make sense as high-end formal/fantasy wedding attire (no random merging lines or nonsensical accessories).
- Ensure anatomical correctness, especially in hands, faces, and clothing folds.
- The couple's faces MUST perfectly match the facial features, hairstyles, and likeness of the reference photo, but translated into high-quality cinematic anime realism.
- The artwork must be perfectly formatted for a 5:7 vertical full-art card (no physical borders or text).

SCENE: A beautiful sunset over a peaceful lake with a stone bridge (inspired by the reference photo)."""

VARIANTS = [
    "Concept 1: The couple stands on the scenic bridge at golden hour. They wear elegant, coherent white wedding attire. A vibrant school of Luvdisc swims in the glowing water below. A pair of Swablu and a graceful Togekiss soar in the warm twilight sky above. Highly detailed, professional hand-drawn aesthetic.",
    "Concept 2: An intimate, cinematic medium shot of the couple holding hands on the bridge, looking deeply into each other's eyes. Flawless, realistic anime art style. A cute Eevee and Pikachu sit beside them on the stone wall. In the background lake, Luvdiscs leap gracefully out of the water. Incredible lighting and depth.",
    "Concept 3: An epic, sweeping wide-angle shot of the bridge at sunset. The couple is perfectly recognizable, wearing immaculate and logical formal wear. They are surrounded by a joyful celebration of Pokémon—Lapras rests in the water alongside Luvdiscs, and a majestic Milotic arches gracefully in the background. Masterpiece quality."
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
    if not REF_IMG_PATH.exists():
        print(f"ERROR: Reference image not found at {REF_IMG_PATH}", flush=True)
        return 1
        
    api_key = API_KEY_PATH.read_text(encoding="utf-8").strip()
    client = genai.Client(api_key=api_key)
    
    ref_img = Image.open(REF_IMG_PATH).convert("RGB")
    
    print("Starting batch generation of 3 refined Wedding concepts...", flush=True)
    
    for i, concept in enumerate(VARIANTS):
        idx = i + 1
        final_path = OUT_DIR / f"refined_wedding_concept_{idx:02d}.jpg"
        if final_path.exists():
            final_path.unlink()
            
        full_prompt = f"{BASE_PROMPT}\n\n{concept}"
        
        max_attempts = 3
        backoff_sec = 6
        
        for attempt in range(1, max_attempts + 1):
            print(f"Generating Refined Concept {idx}/3...", flush=True)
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
                        raw_path = OUT_DIR / f"raw_refined_concept_{idx:02d}.{ext}"
                        raw_path.write_bytes(part.inline_data.data)
                        
                        crop_to_5x7(raw_path, final_path)
                        print(f"Successfully generated concept {idx} at: {final_path.name}", flush=True)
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
