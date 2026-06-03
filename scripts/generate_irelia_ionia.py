import sys
import time
import random
from pathlib import Path
from google import genai
from PIL import Image

ROOT = Path(r"C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a")
API_KEY_PATH = ROOT / "api_key.txt"
OUT_DIR = ROOT / "irelia_ionia_outputs"

# References
STYLE_REF = Path(r"C:\Users\leric\.gemini\antigravity\brain\17ff59c8-8086-4ed2-a8d5-710a94ba2657\media__1779644639659.jpg")
CHAR_REF = Path(r"C:\Users\leric\.gemini\antigravity\brain\17ff59c8-8086-4ed2-a8d5-710a94ba2657\media__1779644645668.jpg")

CARD_SIZE = (745, 1043) # 5:7 ratio

# Variations to make each prompt slightly different
VARIATIONS = [
    "She is sitting on a woven tatami mat in a traditional Ionian home, gently petting a fluffy white cat with blue eyes. Sunlight streaming through a paper screen window.",
    "She is relaxing on a plush cushion by an open window overlooking pink cherry blossoms. A small ginger tabby cat is playfully batting at her hair. Soft morning lighting.",
    "She is wearing comfortable, loose-fitting traditional Ionian robes, holding a sleek black cat in her lap. The room has wooden architecture and bonsai trees. Warm afternoon glow.",
    "She is lying on her stomach on a rug, making a playful face at a calico cat sitting in front of her. The background shows a peaceful Ionian courtyard.",
    "She is holding up a small feather toy for an energetic gray kitten. She looks relaxed and happy. Traditional Ionian sliding doors in the background.",
    "She is sitting by a low wooden tea table, gently stroking a sleeping orange cat beside a steaming cup of tea. Soft, diffused natural light.",
    "She is laughing as a playful tuxedo cat climbs onto her shoulder. She is wearing casual, soft silk sleepwear in a serene, plant-filled Ionian bedroom.",
    "She is taking a casual selfie while a majestic, long-haired white cat rests its chin on her arm. The background is a quiet Ionian garden at dusk.",
    "She is gently booping the nose of a curious tortoiseshell cat. She has her hair tied up in a messy bun, enjoying a lazy off-day in her wooden home.",
    "She is curled up on a sofa with a chunky striped tabby cat resting on her chest. Gentle, golden hour sunlight illuminating the tranquil room."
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
    style_img = Image.open(STYLE_REF).convert("RGB")
    
    print("Starting generation of 10 Irelia Off-Day Concepts...", flush=True)
    
    for idx, variation in enumerate(VARIATIONS, start=1):
        final_path = OUT_DIR / f"irelia_ionia_{idx:02d}.jpg"
        if final_path.exists():
            final_path.unlink()
            
        full_prompt = f"""You are a master character artist. Create a BRAND NEW IMAGE.
Input Image 1: STRICTLY FOR ART STYLE. Use this exact photorealistic, 3D, high-fidelity lighting and rendering style.
Input Image 2: CHARACTER REFERENCE. This is Irelia. Keep her facial structure, purple hair, and general identity.

SCENE DESCRIPTION:
Irelia is at home in Ionia on her day off, playing with her cat.
Specific detail for this image: {variation}

CRITICAL INSTRUCTIONS:
- DO NOT just face-swap the input images. Generate a completely new scene from scratch.
- The art style MUST perfectly match the photorealistic 3D render style of Input Image 1.
- She should look relaxed, off-duty, and casual. No heavy armor or weapons.
- The environment should look like a cozy, traditional home in Ionia.
- Aspect ratio: 5:7 vertical framing."""
        
        max_attempts = 3
        backoff_sec = 6
        
        for attempt in range(1, max_attempts + 1):
            print(f"Generating Irelia Concept {idx}/10...", flush=True)
            try:
                response = client.models.generate_content(
                    model="gemini-3-pro-image-preview",
                    contents=[full_prompt, style_img, char_img],
                )
                
                success = False
                for part in response.parts:
                    if part.inline_data:
                        mime = part.inline_data.mime_type or "image/jpeg"
                        ext = {"image/png": "png", "image/jpeg": "jpg", "image/webp": "webp"}.get(mime, "jpg")
                        raw_path = OUT_DIR / f"raw_irelia_ionia_{idx:02d}.{ext}"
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
