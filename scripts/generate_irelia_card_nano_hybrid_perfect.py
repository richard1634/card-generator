import sys
import time
from pathlib import Path
from google import genai
from PIL import Image, ImageDraw

ROOT = Path(r"C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a")
API_KEY_PATH = ROOT / "api_key.txt"
OUT_DIR = ROOT / "irelia_climber_card_outputs"

# The chosen pristine source cards with 100% perfect spacing, padding, and artwork
SOURCE_CARDS = [
    OUT_DIR / "irelia_climber_card_01.jpg",
    OUT_DIR / "irelia_climber_card_02.jpg",
    OUT_DIR / "irelia_climber_card_03.jpg"
]

def main():
    OUT_DIR.mkdir(exist_ok=True, parents=True)
    
    if not API_KEY_PATH.exists():
        print(f"ERROR: API key file not found", flush=True)
        return 1
        
    api_key = API_KEY_PATH.read_text(encoding="utf-8").strip()
    client = genai.Client(api_key=api_key)
    
    print("Starting Perfect Seamless Hybrid Card Edit via AI Nano Banana Pro...", flush=True)
    
    # We will process each of the 3 pristine cards
    for idx, card_path in enumerate(SOURCE_CARDS, 1):
        if not card_path.exists():
            print(f"ERROR: Source card not found at: {card_path}", flush=True)
            continue
            
        print(f"\nProcessing Card {idx}/3: {card_path.name}...", flush=True)
        
        # Load pristine image
        original_img = Image.open(card_path).convert("RGB")
        w, h = original_img.size
        
        # Crop region containing ONLY the text: x=1400 to 2500, y=3800 to 3980
        # Width: 1100, Height: 180
        x1, y1, x2, y2 = 1400, 3800, 2500, 3980
        crop_box = (x1, y1, x2, y2)
        crop_img = original_img.crop(crop_box)
        
        full_prompt = """You are an ultra-precise TCG graphic editor.
Input Image: A cropped segment from the bottom-right margin of a trading card.

CRITICAL INSTRUCTIONS:
1. Locate the text "Pandart Studio" (positioned to the right of the feather quill pen icon).
2. Replace ONLY the words "Pandart Studio" with "Arcane Labs".
3. The resulting text must read: "Arcane Labs • ©2025RGI".
4. Use the exact same font, styling, slanted italicization, size, alignment, and off-white color. Ensure the text is extremely sharp and crisp.
5. DO NOT change, warp, or move anything else in the crop. The feather quill pen icon, the dot, the copyright symbol and text "©2025RGI" MUST remain 100% identical to the input crop.
6. The output image MUST maintain the exact same horizontal layout and spacing."""
        
        max_attempts = 3
        backoff_sec = 6
        success = False
        
        for attempt in range(1, max_attempts + 1):
            print(f"Sending bottom crop {idx} to AI Nano Banana Pro (Attempt {attempt})...", flush=True)
            try:
                response = client.models.generate_content(
                    model="gemini-3-pro-image-preview",
                    contents=[full_prompt, crop_img],
                )
                
                for part in response.parts:
                    if part.inline_data:
                        raw_crop_path = OUT_DIR / f"raw_hybrid_crop_{idx:02d}.jpg"
                        raw_crop_path.write_bytes(part.inline_data.data)
                        
                        # Load the AI edited crop
                        edited_crop = Image.open(raw_crop_path).convert("RGB")
                        
                        # Resize the edited crop back to the exact original crop box dimensions (1100 x 180)
                        edited_crop = edited_crop.resize((x2 - x1, y2 - y1), Image.Resampling.LANCZOS)
                        
                        # Create an alpha mask for seamless feather blending
                        # We want a 20-pixel soft feather on the edges so there are absolutely zero visible seams
                        mask = Image.new("L", (x2 - x1, y2 - y1), 255)
                        draw = ImageDraw.Draw(mask)
                        
                        # Draw gradient borders to blend seamlessly
                        feather = 30
                        for i in range(feather):
                            alpha = int(255 * (i / feather))
                            # Top edge
                            draw.line([(0, i), (x2 - x1, i)], fill=alpha)
                            # Bottom edge
                            draw.line([(0, y2 - y1 - 1 - i), (x2 - x1, y2 - y1 - 1 - i)], fill=alpha)
                            # Left edge
                            draw.line([(i, 0), (i, y2 - y1)], fill=alpha)
                            # Right edge
                            draw.line([(x2 - x1 - 1 - i, 0), (x2 - x1 - 1 - i, y2 - y1)], fill=alpha)
                            
                        # Paste the edited crop back onto a copy of the pristine card using the seamless alpha mask
                        final_card = original_img.copy()
                        final_card.paste(edited_crop, (x1, y1), mask)
                        
                        # Save the final card
                        final_path = OUT_DIR / f"irelia_climber_card_final_{idx:02d}.jpg"
                        final_card.save(final_path, quality=100, subsampling=0)
                        
                        print(f"SUCCESS! Spacing-Preserved 4K Card saved to: {final_path.name}", flush=True)
                        success = True
                        break
                        
                if success:
                    if raw_crop_path.exists():
                        raw_crop_path.unlink()
                    break
                    
            except Exception as e:
                print(f"Attempt {attempt} failed with error: {e}", flush=True)
                if attempt < max_attempts:
                    time.sleep(backoff_sec)
                    backoff_sec *= 1.5
                    
        if success:
            if idx < 3:
                time.sleep(15) # Rate limiting sleep
                
    print("\nPerfect hybrid batch generation complete!", flush=True)
    return 0

if __name__ == "__main__":
    sys.exit(main())
