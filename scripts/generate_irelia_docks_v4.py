import sys
import time
from pathlib import Path
from google import genai
from PIL import Image

ROOT = Path(r"C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a")
API_KEY_PATH = ROOT / "api_key.txt"
OUT_DIR = ROOT / "irelia_ionia_docks_v4_outputs"

# References
STYLE_REF = Path(r"C:\Users\leric\.gemini\antigravity\brain\17ff59c8-8086-4ed2-a8d5-710a94ba2657\media__1779644639659.jpg")
CHAR_REF = Path(r"C:\Users\leric\Downloads\663441_in_1000x1000.jpg")
SCENE_REF = Path(r"C:\Users\leric\.gemini\antigravity\brain\17ff59c8-8086-4ed2-a8d5-710a94ba2657\media__1779650046441.png")
OUTFIT_REF = Path(r"C:\Users\leric\.gemini\antigravity\brain\17ff59c8-8086-4ed2-a8d5-710a94ba2657\media__1779651845225.jpg")

CARD_SIZE = (745, 1043) # 5:7 ratio, ~1K

# 3 variations based on 07, 3 based on 08, 3 based on 05
PROMPTS = [
    # Based on 07 (Embracing cat)
    ("She has her eyes closed with a deeply fulfilled expression as she closely embraces the majestic white cat. "
     "She is standing near the edge of the majestic stone docks. This is a personal, intimate portrait, not a selfie.", "07_embrace"),
    ("She has her eyes closed with a deeply fulfilled expression as she closely embraces the majestic white cat. "
     "She is standing near the edge of the majestic stone docks. This is a personal, intimate portrait, not a selfie.", "07_embrace"),
    ("She has her eyes closed with a deeply fulfilled expression as she closely embraces the majestic white cat. "
     "She is standing near the edge of the majestic stone docks. This is a personal, intimate portrait, not a selfie.", "07_embrace"),

    # Based on 08 (Cat on lap and bigger)
    ("She is meditating peacefully near the towering pillars of the docks. The majestic white cat is quite big, chunky, and resting heavily directly on her lap.", "08_lapcat"),
    ("She is meditating peacefully near the towering pillars of the docks. The majestic white cat is quite big, chunky, and resting heavily directly on her lap.", "08_lapcat"),
    ("She is meditating peacefully near the towering pillars of the docks. The majestic white cat is quite big, chunky, and resting heavily directly on her lap.", "08_lapcat"),

    # Based on 05 (Relaxing on mat, centered)
    ("She is relaxing on a woven mat laid out on the high stone terraces of the docks, watching the sunset while stroking the majestic white cat. "
     "She must be perfectly centered in the frame.", "05_centered"),
    ("She is relaxing on a woven mat laid out on the high stone terraces of the docks, watching the sunset while stroking the majestic white cat. "
     "She must be perfectly centered in the frame.", "05_centered"),
    ("She is relaxing on a woven mat laid out on the high stone terraces of the docks, watching the sunset while stroking the majestic white cat. "
     "She must be perfectly centered in the frame.", "05_centered"),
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
    
    style_img = Image.open(STYLE_REF).convert("RGB")
    char_img = Image.open(CHAR_REF).convert("RGB")
    scene_img = Image.open(SCENE_REF).convert("RGB")
    outfit_img = Image.open(OUTFIT_REF).convert("RGB")
    
    print("Starting generation of 9 Irelia Docks V4 Concepts...", flush=True)
    
    for idx, (variation, prefix) in enumerate(PROMPTS, start=1):
        final_path = OUT_DIR / f"irelia_docks_v4_{prefix}_{idx:02d}.jpg"
        if final_path.exists():
            final_path.unlink()
            
        full_prompt = f"""You are a master 3D CGI artist and cinematographer. Create a BRAND NEW IMAGE from scratch.
Input Image 1: STRICTLY FOR ART STYLE. Replicate this high-end, 3D CGI, photorealistic rendering style exactly.
Input Image 2: CHARACTER REFERENCE. This is Irelia. Keep her facial structure, hair color, and general identity.
Input Image 3: SCENE REFERENCE. The environment MUST closely resemble these soaring Ionian stone decks/docks and pillars.
Input Image 4: OUTFIT AND CAT REFERENCE. The character MUST be wearing the exact same casual beige/tan wrap outfit shown in this image. 

SCENE DESCRIPTION:
Irelia is outside at the majestic Ionian stone decks/docks (Input 3).
She is wearing the beige wrap outfit from Input 4.
She is playing with a majestic, fluffy, long-haired pure white cat.

Specific detail for this image: {variation}

CRITICAL COMPOSITION INSTRUCTIONS FOR TRADING CARD ART:
- Irelia must be the PRIMARY FOCUS.
- Frame the shot closer to her (medium portrait/medium-full shot). She MUST be perfectly CENTERED.
- OUTFIT: She MUST wear the beige wrap outfit from Input 4.
- CAT: The cat MUST be a fluffy white cat. DO NOT generate any other color cat.
- Aspect ratio: 5:7 vertical framing."""
        
        max_attempts = 3
        backoff_sec = 6
        
        for attempt in range(1, max_attempts + 1):
            print(f"Generating Concept {idx}/9 ({prefix})...", flush=True)
            try:
                response = client.models.generate_content(
                    model="gemini-3-pro-image-preview",
                    contents=[full_prompt, style_img, char_img, scene_img, outfit_img],
                )
                
                success = False
                for part in response.parts:
                    if part.inline_data:
                        mime = part.inline_data.mime_type or "image/jpeg"
                        ext = {"image/png": "png", "image/jpeg": "jpg", "image/webp": "webp"}.get(mime, "jpg")
                        raw_path = OUT_DIR / f"raw_v4_{idx:02d}.{ext}"
                        raw_path.write_bytes(part.inline_data.data)
                        
                        crop_to_5x7(raw_path, final_path)
                        print(f"Successfully generated concept {idx} at: {final_path.name}", flush=True)
                        success = True
                        break
                        
                if success:
                    if idx < 9:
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
