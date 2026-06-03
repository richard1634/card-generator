import sys
import time
from pathlib import Path
from google import genai
from PIL import Image

ROOT = Path(r"C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a")
API_KEY_PATH = ROOT / "api_key.txt"
OUT_DIR = ROOT / "irelia_bunny_05_4k_shiny_blades_fixed"

REF_IMG = Path(r"C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a\irelia_bunny_05_stage\raw_stage_05.jpg")
BLADE_IMG = Path(r"C:\Users\leric\Downloads\irelia-blade-3d-model-low-poly-obj-fbx-blend-dae.jpg")

# 4K portrait resolution (roughly 2800x3920 to maintain 5:7 ratio)
CARD_SIZE = (2800, 3920)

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
        blade_image = Image.open(BLADE_IMG).convert("RGB")
    except Exception as e:
        print(f"ERROR loading reference images: {e}")
        return 1
    
    print("Starting generation of 5 Remixed Bunny 05 Concepts (Shiny Uniform No-Hilt Blades) at 4K...", flush=True)
    
    prompt = """You are a master 3D character artist for high-end League of Legends cinematics.

Input Image 1: EXACT COMPOSITION, POSE, CHARACTER, AND OUTFIT REFERENCE. You MUST recreate this exact beautiful image.
Input Image 2: EXACT BLADE 3D MODEL REFERENCE. This is the exact 3D prop you must render as her weapons.

Apply the following CRITICAL tweaks to Image 1:

1. BLADE CONSISTENCY, REALISM & NO HILTS (CRITICAL NEW FIX): Replace the current swords entirely with the exact 3D blade model shown in Input Image 2. CRITICALLY: Every single blade in the halo MUST be an exact, identical copy of the reference model. Do not make some look different than others; they must all perfectly match the reference geometry uniformly. CRITICALLY: DO NOT DRAW HILTS OR HANDLES ON ANY BLADE. Furthermore, drastically increase the REALISM and SHINE of the blades. Make them look like highly polished, reflective, ultra-realistic premium metal catching the neon stage lights beautifully. Arrange them in a perfect circle/halo.
2. ADD FACE MIC: Give Irelia a sleek, professional pop-idol headset face mic resting near her mouth.
3. HAT FIX: The blue denim bunny ear hat MUST look distressed (frayed edges, slightly worn denim). CRITICALLY: DO NOT write any text on the hat. Remove the 'K/DA' text completely. However, you MUST perfectly preserve the exact shape, color, and look of the blue denim bunny ear hat.
4. PRESERVE EVERYTHING ELSE: You MUST perfectly preserve everything else about the image. Keep her beautiful face, incredibly long flowing dark hair, the white distressed crop top with 'IONIA' on it, the massive K/DA stage screen background, and her floating tiara. Change nothing else about her pose, expression, or clothing.
5. STYLE: Maintain the exact same premium, flawless high-end 3D CGI cinematic character render style with perfect studio-quality lighting and realistic skin textures. Render it at maximum 4K quality.

CRITICAL NEGATIVE PROMPT: DO NOT DRAW HILTS OR HANDLES ON THE BLADES. DO NOT MAKE THE BLADES INCONSISTENT. DO NOT put any text on the hat. DO NOT put any text overlays or watermarks on the art itself. The ONLY text allowed is 'IONIA' on the shirt and 'K/DA' on the massive background stage screen. 

CRITICAL FRAMING:
- Maintain the exact vertical portrait aspect ratio (5:7).
- Position her exactly as she is in the reference image.
"""
    
    total_images = 5
    for idx in range(1, total_images + 1):
        final_path = OUT_DIR / f"irelia_bunny_4k_shiny_fixed_{idx:02d}.jpg"
        
        if final_path.exists():
            final_path.unlink()
            
        max_attempts = 3
        backoff_sec = 6
        
        for attempt in range(1, max_attempts + 1):
            print(f"Generating 4K Shiny Fixed Blades Concept {idx}/{total_images}...", flush=True)
            try:
                response = client.models.generate_content(
                    model="gemini-3-pro-image-preview",
                    contents=[prompt, ref_image, blade_image],
                )
                
                success = False
                for part in response.parts:
                    if part.inline_data:
                        mime = part.inline_data.mime_type or "image/jpeg"
                        ext = {"image/png": "png", "image/jpeg": "jpg", "image/webp": "webp"}.get(mime, "jpg")
                        raw_path = OUT_DIR / f"raw_4k_shiny_fixed_{idx:02d}.{ext}"
                        raw_path.write_bytes(part.inline_data.data)
                        
                        crop_to_5x7(raw_path, final_path)
                        print(f"Successfully generated 4K concept {idx} at: {final_path.name}", flush=True)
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
