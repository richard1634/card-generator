import sys
import time
from pathlib import Path
from google import genai
from PIL import Image

ROOT = Path(r"C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a")
API_KEY_PATH = ROOT / "api_key.txt"
OUT_DIR = ROOT / "irelia_climber_card_outputs"

# Reference Paths
BASE_REF = ROOT / "generated_outputs" / "irelia_climber_armor_sky_natural_01.jpg"
OVERLAY_REF = Path(r"C:\Users\leric\Downloads\663441_in_1000x1000.jpg")

# 4K vertical TCG card size (5:7 ratio)
CARD_SIZE = (2857, 4000)

def crop_and_upscale(raw_path: Path, target_path: Path) -> Path:
    """Crops a raw image to 5:7 aspect ratio and upscales it to 4K using Lanczos filtering for maximum text sharpness."""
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
        
    if not BASE_REF.exists():
        print(f"ERROR: Base artwork not found at: {BASE_REF}", flush=True)
        return 1
        
    if not OVERLAY_REF.exists():
        print(f"ERROR: Overlay reference not found at: {OVERLAY_REF}", flush=True)
        return 1
        
    api_key = API_KEY_PATH.read_text(encoding="utf-8").strip()
    client = genai.Client(api_key=api_key)
    
    base_img = Image.open(BASE_REF).convert("RGB")
    overlay_img = Image.open(OVERLAY_REF).convert("RGB")
    
    print("Starting generation of 3 Irelia Climber Cards with UI Overlays (Nano Banana Pro)...", flush=True)
    
    total_images = 3
    for idx in range(1, total_images + 1):
        final_path = OUT_DIR / f"irelia_climber_card_{idx:02d}.jpg"
        if final_path.exists():
            final_path.unlink()
            
        full_prompt = """You are a master graphic designer and photo editor. Output at the absolute highest possible quality with extremely sharp, crisp text and borders.
Input Image 1: BASE ARTWORK. This is the master background artwork of Irelia (manga style).
Input Image 2: OVERLAY REFERENCE. Look closely at the TCG card UI, borders, text boxes, text fonts, colors, and layout overlaying this card.

CRITICAL INSTRUCTIONS:
1. BACKGROUND: Use Input Image 1 (the stippled Irelia artwork with the natural sky background) exactly as the base background. DO NOT alter, crop, shift, or paint over a single pixel of her face, hair, hand, flower, or crimson-and-silver armor. Keep the stippling graininess 100% sharp.
2. CARD BORDERS: Cleanly copy the yellow/gold double-line frame borders from Input Image 2 and place them around the border of the card art.
3. TOP-LEFT ICONS: Copy the green plant/crest icon and the purple spiral blades icon from the top-left of Input Image 2, and overlay them vertically stacked in the top-left of the card.
4. NAME BAR: Overlay the dark purple horizontal bar. On its left, include the gold-bordered crest icon showing a gold chestplate. In the center, place a gold-yellow box containing the italicized black text "LEGEND", followed by a black box containing the italicized white text "IRELIA".
5. TITLE BAR: Directly below the name bar, overlay the textured green bar containing the bold white text "Blade Dancer".
6. TEXT BOX: Below the title bar, overlay the semi-transparent black textured rules box.
7. RULES TEXT: Inside the black text box, render the following text with absolute sharpness and the exact same font, sizing, and spacing as seen in Input Image 2:
   "When you choose a friendly unit, you may exhaust me and pay [spiral icon] to ready it."
   "When you conquer, you may pay [1 icon] to ready me."
   Note: Replace the inline icons ([spiral icon] and [1 icon]) with their exact graphical icons from Input Image 2.
8. BOTTOM MARGIN TEXT: At the very bottom margin, overlay:
   - Left side: "SFD • 195/221"
   - Center: A purple diamond star (✦), a feather quill pen icon, and "Pandart Studio • ©2025RGI"
   - Right side: The green crest icon and the purple spiral blades icon.
9. TEXT SHARPNESS: Ensure all text, symbols, and UI lines are rendered with razor-sharp vector-like clarity. There must be zero blur, zero color bleeding, and zero artifacts in the text.
Aspect ratio: 5:7 vertical framing."""
        
        max_attempts = 3
        backoff_sec = 6
        
        for attempt in range(1, max_attempts + 1):
            print(f"Generating Card {idx}/{total_images}...", flush=True)
            try:
                response = client.models.generate_content(
                    model="gemini-3-pro-image-preview",
                    contents=[full_prompt, base_img, overlay_img],
                )
                
                success = False
                for part in response.parts:
                    if part.inline_data:
                        raw_path = OUT_DIR / f"raw_irelia_card_{idx:02d}.jpg"
                        raw_path.write_bytes(part.inline_data.data)
                        
                        crop_and_upscale(raw_path, final_path)
                        print(f"Successfully generated 4K card {idx} at: {final_path.name}", flush=True)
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
