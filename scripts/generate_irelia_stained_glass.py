import sys
import time
from pathlib import Path
from google import genai
from PIL import Image

ROOT = Path(r"C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a")
API_KEY_PATH = ROOT / "api_key.txt"
OUT_DIR = ROOT / "irelia_stained_glass_outputs"

# References
CHAR_REF = Path(r"C:\Users\leric\Downloads\663441_in_1000x1000.jpg")

CARD_SIZE = (745, 1043) # 5:7 ratio, ~1K

# 5 different creative concepts
CONCEPTS = [
    ("She is standing elegantly inside an ancient grand cathedral. A massive, intricate stained glass window behind her casts vibrant, colorful geometric lighting across her face and her levitating blades.", "01_cathedral_light"),
    ("She is floating mid-air, her levitating blades forming a halo around her as a massive stained glass window shatters in slow motion behind her, catching the brilliant sunlight in the colorful shards.", "02_shattered_glass"),
    ("A quiet, moody, close-up portrait of Irelia resting her back against a giant circular stained glass window depicting Ionian legends. The glass glows softly in the cool moonlight.", "03_moonlight_portrait"),
    ("An action-packed dynamic shot of Irelia lunging forward, slicing her blades through a dark, corrupted stained glass window, the bright colorful shards flying around her dynamically.", "04_dynamic_strike"),
    ("She is meditating peacefully on the marble floor of a sunlit temple, surrounded by towering stained glass pillars that project a breathtaking kaleidoscope of radiant colors all over the ground and her clothing.", "05_kaleidoscope_temple")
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
        print(f"ERROR: API key file not found", flush=True)
        return 1
        
    api_key = API_KEY_PATH.read_text(encoding="utf-8").strip()
    client = genai.Client(api_key=api_key)
    
    char_img = Image.open(CHAR_REF).convert("RGB")
    
    print("Starting generation of 5 Irelia Stained Glass Concepts...", flush=True)
    
    for idx, (concept_desc, prefix) in enumerate(CONCEPTS, start=1):
        final_path = OUT_DIR / f"irelia_stained_glass_{prefix}.jpg"
        if final_path.exists():
            final_path.unlink()
            
        full_prompt = f"""You are a master digital artist and cinematographer specializing in hyper-detailed, masterpiece fantasy art (similar to League of Legends premium splash art).
Input Image 1: CHARACTER REFERENCE. This is Irelia. Keep her facial structure, hair color, and general identity.

CREATE A BRAND NEW IMAGE FROM SCRATCH based on this concept:
{concept_desc}

CRITICAL INSTRUCTIONS:
- The art style MUST be incredibly high quality, hyper-detailed, with dramatic cinematic lighting. 
- The stained glass elements must be intricate, colorful, and highly realistic. The interaction of light passing through the stained glass and illuminating Irelia is the core focus of the image.
- Ensure Irelia is clearly the focal point.
- Aspect ratio: 5:7 vertical framing."""
        
        max_attempts = 3
        backoff_sec = 6
        
        for attempt in range(1, max_attempts + 1):
            print(f"Generating Stained Glass Concept {idx}/5 ({prefix})...", flush=True)
            try:
                response = client.models.generate_content(
                    model="gemini-3-pro-image-preview",
                    contents=[full_prompt, char_img],
                )
                
                success = False
                for part in response.parts:
                    if part.inline_data:
                        mime = part.inline_data.mime_type or "image/jpeg"
                        ext = {"image/png": "png", "image/jpeg": "jpg", "image/webp": "webp"}.get(mime, "jpg")
                        raw_path = OUT_DIR / f"raw_stained_glass_{idx:02d}.{ext}"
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
