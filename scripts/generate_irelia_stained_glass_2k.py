import sys
import time
from pathlib import Path
from google import genai
from PIL import Image

ROOT = Path(r"C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a")
API_KEY_PATH = ROOT / "api_key.txt"
OUT_DIR = ROOT / "irelia_true_stained_glass_2k"

# References
BASE_REF = Path(r"C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a\irelia_quiet_grace_4k_final\irelia_quiet_grace_4k_05.jpg")

# 2K resolution at 5:7 aspect ratio
CARD_SIZE = (1428, 2000) 

# 10 truly traditional stained glass designs, Asian/Ionian inspired
STYLES = [
    ("Classic Ionian Mandala", "A traditional stained glass mandala using simple Ionian geometry, thick black lead lines, and luminous translucent pastel glass shards."),
    ("Minimalist Bamboo Panes", "Tall, simple bamboo stalks constructed purely from green and gold translucent glass panels separated by thick black lead cames."),
    ("Geometric Cloud Swirls", "Traditional Asian cloud motifs built out of curved, frosted stained glass panes strongly outlined with thick dark lead lines."),
    ("Stained Glass Lotus", "A large, elegant lotus flower made of distinct pink and white glass shards held together by thick lead lines, light shining through."),
    ("Abstract Cresting Waves", "Simple stylized waves constructed of translucent blue and teal glass shards separated by heavy black lead outlines."),
    ("Origami Crane Shards", "A soaring crane shape made of sharp, angular colored stained glass shards with prominent thick lead cames."),
    ("Torii Gate Panes", "A minimalist Torii gate built from warm orange and red translucent glass panels connected by thick dark lead lines."),
    ("Cherry Blossom Panes", "Simple, distinct sakura petals made of pink frosted glass shards strongly outlined by thick black lead cames."),
    ("Spiritual Glass Ribbons", "Flowing magic ribbons constructed from glowing purple and gold stained glass pieces with thick black lead outlines."),
    ("Zen Sand Ripples", "Concentric circular ripples made of frosted and clear stained glass shards with distinct dark lead cames separating each pane.")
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

    # High-quality Lanczos upscaling to 2K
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
    
    base_img = Image.open(BASE_REF).convert("RGB")
    
    print("Starting generation of 10 True Stained Glass Concepts at 2K...", flush=True)
    
    for idx, (name, bg_desc) in enumerate(STYLES, start=1):
        prefix = name.lower().replace(" ", "_")
        final_path = OUT_DIR / f"irelia_2k_true_glass_{idx:02d}_{prefix}.jpg"
        if final_path.exists():
            final_path.unlink()
            
        full_prompt = f"""You are a master photo editor and stained glass artisan. Output at maximum 2K resolution.
Input Image 1: BASE ARTWORK. This is the exact artwork image you must use.

CRITICAL INSTRUCTIONS:
- You must PERFECTLY maintain the character (Irelia), her exact pose, the elegant Asian art style, her expression, and the framing from Input Image 1. DO NOT change the character at all.
- THE ONLY CHANGE: Replace the background behind her with this specific TRUE STAINED GLASS design: {bg_desc}
- The background MUST look like a genuine, physical stained glass window: it must have thick black lead lines/cames separating distinct colored, translucent glass shards. Sunlight should appear to be shining through the glass panes.
- IMPORTANT: The entire stained glass pattern MUST completely dissolve and fade into a clean, empty white background at the bottom of the image, exactly like the original base image. The fade to white is mandatory.
- Keep the stained glass design simple and elegant so it does not distract from the character.
- Aspect ratio: 5:7 vertical framing."""
        
        max_attempts = 3
        backoff_sec = 6
        
        for attempt in range(1, max_attempts + 1):
            print(f"Generating 2K Concept {idx}/10 ({name})...", flush=True)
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
                        raw_path = OUT_DIR / f"raw_2k_true_glass_{idx:02d}.{ext}"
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
