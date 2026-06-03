import sys
import time
from pathlib import Path
from google import genai
from PIL import Image

ROOT = Path(r"C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a")
API_KEY_PATH = ROOT / "api_key.txt"
OUT_DIR = ROOT / "akali_card_overlay_irelia_ui"

# References
BASE_REF = ROOT / "akali_newjeans_concept_13" / "akali_concept_13_03.jpg"
OVERLAY_REF = Path(r"C:\Users\leric\.gemini\antigravity\brain\17ff59c8-8086-4ed2-a8d5-710a94ba2657\media__1779653827780.jpg")

# 4K resolution at 5:7 aspect ratio
CARD_SIZE = (2857, 4000) 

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
    im.save(target_path, quality=100, subsampling=0)
    return target_path

def main():
    OUT_DIR.mkdir(exist_ok=True, parents=True)
    
    if not API_KEY_PATH.exists():
        print(f"ERROR: API key file not found", flush=True)
        return 1
        
    api_key = API_KEY_PATH.read_text(encoding="utf-8").strip()
    client = genai.Client(api_key=api_key)
    
    try:
        base_img = Image.open(BASE_REF).convert("RGB")
        overlay_img = Image.open(OVERLAY_REF).convert("RGB")
    except Exception as e:
        print(f"ERROR loading reference images: {e}")
        return 1
    
    print("Starting generation of 3 Akali Cards with Irelia UI...", flush=True)
    
    for idx in range(1, 4):
        final_path = OUT_DIR / f"akali_irelia_ui_{idx:02d}.jpg"
        if final_path.exists():
            final_path.unlink()
            
        full_prompt = """You are a master graphic designer and photo editor. Output at the absolute maximum 4K resolution, highest possible fidelity.
Input Image 1: BASE ARTWORK. This is the exact artwork image you must use for the background.
Input Image 2: OVERLAY REFERENCE. Look closely at the trading card UI, text, borders, layout, and graphic elements overlaying the art.

CRITICAL INSTRUCTIONS:
- You must recreate the artwork of Input Image 1 pixel-for-pixel as the base background. DO NOT alter the art of Input Image 1 (keep her exact face, pink bunny shirt, backpack straps, blue pants, daggers, etc).
- You must cleanly transfer the UI layout, borders, icons, and text layout from Input Image 2 onto the artwork.
- Since this is Akali, change the name text from "Irelia" to "Akali". You can keep the other UI elements ("5", "4", "FERVENT", "DEFLECT") exactly as they are in the reference just to match the layout perfectly.
- FIX 1: The top left corner with the number "5" MUST sit cleanly over the background art of Input Image 1. DO NOT accidentally copy the purple hair or original art from Input Image 2 behind the "5". The "5" icon should be totally transparent to the background art beneath it.
- FIX 2: At the very bottom right, there is a small artist credit text. You MUST change the text from "Bo Chen" to "Arcane Labs".
- The UI overlays and text MUST be incredibly sharp, legible, and clean, just like a professionally printed trading card.
- Aspect ratio: 5:7 vertical framing."""
        
        max_attempts = 3
        backoff_sec = 6
        
        for attempt in range(1, max_attempts + 1):
            print(f"Generating Refined 4K Card Overlay {idx}/3...", flush=True)
            try:
                response = client.models.generate_content(
                    model="gemini-3-pro-image-preview",
                    contents=[full_prompt, base_img, overlay_img],
                )
                
                success = False
                for part in response.parts:
                    if part.inline_data:
                        raw_path = OUT_DIR / f"raw_4k_card_irelia_ui_{idx:02d}.jpg"
                        raw_path.write_bytes(part.inline_data.data)
                        
                        crop_to_5x7(raw_path, final_path)
                        print(f"Successfully generated 4K card concept {idx} at: {final_path.name}", flush=True)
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
