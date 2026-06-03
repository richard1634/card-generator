import sys
import time
from pathlib import Path
from google import genai
from PIL import Image

ROOT = Path(r"C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a")
API_KEY_PATH = ROOT / "api_key.txt"
OUT_DIR = ROOT / "irelia_bunny_04_remix_shirt"

REF_IMG = Path(r"C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a\irelia_kda_final_v4\irelia_v4_bunny_04.jpg")

CARD_SIZE = (1500, 2100) # 2K resolution at 5:7 ratio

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
        ref_image = Image.open(REF_IMG).convert("RGB")
    except Exception as e:
        print(f"ERROR loading reference image: {e}")
        return 1
    
    print("Starting generation of 7 Remixed Bunny 04 (IONIA Shirt) Concepts at 2K...", flush=True)
    
    prompt = """You are a master 3D character artist for high-end League of Legends cinematics.
Input Image 1: EXACT COMPOSITION, POSE, CHARACTER, AND OUTFIT REFERENCE. You MUST recreate this exact beautiful image, but apply the following CRITICAL fixes to clean it up:

1. BACKGROUND FIX: The background must be a clean, coherent, realistic K/DA music stage. It must 'make sense'. DO NOT draw random chaotic floating objects in the room. The stage screens in the background MUST have the text 'K/DA' clearly written on them as a neon sign or digital display.
2. BLADE FIX: The floating objects behind her MUST be clearly defined as Irelia's signature long, sharp, multi-segmented metallic swords. They should look like distinct, beautifully designed weapons, not messy overlapping shapes.
3. SHIRT FIX (CRITICAL): The white distressed crop top MUST have the word 'IONIA' clearly written on the front or back of it (wherever it fits naturally in the design). 
4. HAT KEEP: The blue denim bunny ear hat MUST stay exactly as it is in the reference image (with 'K/DA' written on it).
5. TIARA FIX: Irelia's signature metallic Ionian tiara MUST be slightly visible resting on her forehead just underneath the rim of the hat.
6. PRESERVE CHARACTER & OUTFIT: You MUST perfectly preserve her beautiful face, incredibly long flowing dark hair, and the baggy blue jeans with chains. Change nothing else about her pose or clothing.
7. STYLE: Maintain the exact same premium, high-end 3D CGI cinematic character render style. Flawless lighting and skin texture.

CRITICAL NEGATIVE PROMPT: DO NOT put any text overlays or watermarks on the art itself. The ONLY text allowed is 'IONIA' on the shirt, 'K/DA' on the hat, and 'K/DA' on the background stage screens. DO NOT write anything else.

CRITICAL FRAMING:
- Maintain the exact vertical portrait aspect ratio (5:7).
- Position her exactly as she is in the reference image.
"""
    
    total_images = 7
    for idx in range(1, total_images + 1):
        final_path = OUT_DIR / f"irelia_bunny_shirt_remix_{idx:02d}.jpg"
        
        if final_path.exists():
            final_path.unlink()
            
        max_attempts = 3
        backoff_sec = 6
        
        for attempt in range(1, max_attempts + 1):
            print(f"Generating 2K Shirt Remix Concept {idx}/{total_images}...", flush=True)
            try:
                response = client.models.generate_content(
                    model="gemini-3-pro-image-preview",
                    contents=[prompt, ref_image],
                )
                
                success = False
                for part in response.parts:
                    if part.inline_data:
                        mime = part.inline_data.mime_type or "image/jpeg"
                        ext = {"image/png": "png", "image/jpeg": "jpg", "image/webp": "webp"}.get(mime, "jpg")
                        raw_path = OUT_DIR / f"raw_shirt_remix_{idx:02d}.{ext}"
                        raw_path.write_bytes(part.inline_data.data)
                        
                        crop_to_5x7(raw_path, final_path)
                        print(f"Successfully generated 2K concept {idx} at: {final_path.name}", flush=True)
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
