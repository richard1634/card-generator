import sys
import time
from pathlib import Path
from google import genai
from PIL import Image

ROOT = Path(r"C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a")
API_KEY_PATH = ROOT / "api_key.txt"
OUT_DIR = ROOT / "akali_card_final_text_4k"

# The raw un-cropped custom card with "Akali" already applied, but with incorrect subtitle/rules text.
BASE_REF = ROOT / "akali_card_overlay_custom" / "raw_4k_custom_card_02.jpg"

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
    except Exception as e:
        print(f"ERROR loading reference image: {e}")
        return 1
    
    print("Starting generation of 3 Final Akali Cards with Correct Text...", flush=True)
    
    for idx in range(1, 4):
        final_path = OUT_DIR / f"akali_final_card_{idx:02d}.jpg"
        if final_path.exists():
            final_path.unlink()
            
        full_prompt = """You are a master graphic designer and photo editor. Output at the absolute maximum 4K resolution, highest possible fidelity.
Input Image 1: BASE ARTWORK. This image is a completed TCG card containing artwork and UI overlays.

CRITICAL INSTRUCTIONS:
- PRESERVE EVERYTHING: You must perfectly preserve the character artwork, the borders, the UI framing, the icons, and the name "Akali" exactly as they appear in the image pixel-for-pixel. DO NOT alter the background art or the overall card layout.
- REPLACE SUBTITLE: Locate the subtitle text (which currently says "Loose Cannon") and REPLACE it with "Rogue Assassin". The text styling, size, and placement MUST be as similar as possible to the original text.
- REPLACE DESCRIPTION: Locate the main rules description text block at the bottom and REPLACE it with EXACTLY: "Once per turn: When you play an Ambush unit or reveal a Hidden card during a Showdown, it gains +2 Might for that combat."
- TEXT STYLING: The text styling, font thickness, color, and spacing should perfectly match the official "Riftbound" TCG style shown in the original image. It must look incredibly sharp, professional, and cleanly integrated into the text box.
- Do NOT misspell the new text. Ensure the text sits perfectly within the existing UI frame."""
        
        max_attempts = 3
        backoff_sec = 6
        
        for attempt in range(1, max_attempts + 1):
            print(f"Generating Final Text Card {idx}/3...", flush=True)
            try:
                response = client.models.generate_content(
                    model="gemini-3-pro-image-preview",
                    contents=[full_prompt, base_img],
                )
                
                success = False
                for part in response.parts:
                    if part.inline_data:
                        raw_path = OUT_DIR / f"raw_final_text_{idx:02d}.jpg"
                        raw_path.write_bytes(part.inline_data.data)
                        
                        crop_to_5x7(raw_path, final_path)
                        print(f"Successfully generated 4K card {idx} at: {final_path.name}", flush=True)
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
