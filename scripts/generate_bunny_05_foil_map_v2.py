import sys
import time
from pathlib import Path
from google import genai
from PIL import Image

ROOT = Path(r"C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a")
API_KEY_PATH = ROOT / "api_key.txt"
OUT_DIR = ROOT / "irelia_bunny_05_foil_map_v2"

DEPTH_MAP = Path(r"C:\Users\leric\.gemini\antigravity\brain\17ff59c8-8086-4ed2-a8d5-710a94ba2657\media__1779765913457.png")

CARD_SIZE = (2800, 3920)

def crop_and_resize(raw_path: Path, target_path: Path) -> Path:
    im = Image.open(raw_path).convert("L") # Convert to grayscale just in case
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
    im.save(target_path, quality=98)
    return target_path

def main():
    OUT_DIR.mkdir(exist_ok=True, parents=True)
    
    if not API_KEY_PATH.exists():
        print(f"ERROR: API key file not found", flush=True)
        return 1
        
    api_key = API_KEY_PATH.read_text(encoding="utf-8").strip()
    client = genai.Client(api_key=api_key)
    
    try:
        depth_image = Image.open(DEPTH_MAP).convert("RGB")
    except Exception as e:
        print(f"ERROR loading reference image: {e}")
        return 1
    
    print("Starting generation of 5 Foil Texture Maps (Micro-Texture, UI Masked) at 4K...", flush=True)
    
    prompt = """You are a master graphic designer and print specialist for ultra-premium physical trading cards (TCG).

Input Image 1: DEPTH MAP REFERENCE.

You must generate a Black-and-White FOIL TEXTURE MASK perfectly aligned with this depth map.

CRITICAL INSTRUCTIONS:
1. THE CHARACTER IS BLACK (CRITICAL): The girl in the center MUST be completely filled in with SOLID FLAT BLACK (#000000). She should be a perfect silhouette cutout. Do absolutely not add any texture, detail, or lines to the girl. She is a void in the texture map.
2. UI ELEMENTS ARE BLACK (CRITICAL NEW FIX): Any areas where you see TCG card borders, text boxes, or UI overlays in the depth map MUST also be solid flat black (#000000). We do not want foiling over the card text or borders.
3. BLADE & BACKGROUND MICRO-TEXTURES: The floating blades and the entire background MUST be filled with extremely small, tiny, intricate micro-repeating line textures, concentric circles, geometric patterns, or holographic foil line-art (in stark white/grey). Make the lines REALLY TINY. Make it look like a highly detailed, micro-etched foil/gloss texture plate for a premium ghost-rare TCG card. The blades should have their own distinct cool micro-texture separating them from the background.
4. ALIGNMENT: You MUST perfectly preserve the exact composition, shapes, and positions of the girl, the UI, and the blades from the Input Image. Do not change the layout.

CRITICAL NEGATIVE PROMPT: DO NOT draw the character's face or clothes. DO NOT put texture on the girl. DO NOT put texture on the UI borders or text boxes. The girl and UI must be solid black. DO NOT make the lines thick or blocky.

STYLE: High-contrast black-and-white texture mask, extremely tiny intricate micro-etched vector line art patterns for foil printing.
"""
    
    total_images = 5
    for idx in range(1, total_images + 1):
        final_path = OUT_DIR / f"irelia_bunny_foil_mask_v2_{idx:02d}.jpg"
        
        if final_path.exists():
            final_path.unlink()
            
        max_attempts = 3
        backoff_sec = 6
        
        for attempt in range(1, max_attempts + 1):
            print(f"Generating Foil Mask Concept {idx}/{total_images}...", flush=True)
            try:
                response = client.models.generate_content(
                    model="gemini-3-pro-image-preview",
                    contents=[prompt, depth_image],
                )
                
                success = False
                for part in response.parts:
                    if part.inline_data:
                        mime = part.inline_data.mime_type or "image/jpeg"
                        ext = {"image/png": "png", "image/jpeg": "jpg", "image/webp": "webp"}.get(mime, "jpg")
                        raw_path = OUT_DIR / f"raw_foil_v2_{idx:02d}.{ext}"
                        raw_path.write_bytes(part.inline_data.data)
                        
                        crop_and_resize(raw_path, final_path)
                        print(f"Successfully generated Foil Mask concept {idx} at: {final_path.name}", flush=True)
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
