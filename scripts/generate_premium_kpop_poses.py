import sys
import time
from pathlib import Path
from google import genai
from PIL import Image

ROOT = Path(r"C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a")
API_KEY_PATH = ROOT / "api_key.txt"
OUT_DIR = ROOT / "irelia_premium_kpop_concepts"

STYLE_REF = Path(r"C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a\irelia_newjeans_selfie_v2_concepts\raw_realistic_selfie_04.jpg")

CARD_SIZE = (745, 1043) # 5:7 ratio, 1K drafts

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
    
    try:
        style_img = Image.open(STYLE_REF).convert("RGB")
    except Exception as e:
        print(f"ERROR loading reference image: {e}")
        return 1
    
    print("Starting generation of 10 Premium K-Pop Concepts...", flush=True)
    
    base_prompt = """You are a master character artist and lighter.
Input Image 1: STYLE AND CHARACTER REFERENCE. You MUST use the exact same art style (a beautiful blend of high-end 3D animation and realism) and the exact same NewJeans-inspired Y2K outfit and facial features as this image.

CREATE A BRAND NEW IMAGE FROM SCRATCH:
CHARACTER: Irelia from League of Legends (long dark flowing hair, sharp Ionian features).
STYLE: Keep the beautiful style of the reference image, but IMPROVE the lighting and shading to make it look extremely premium, dynamic, and cinematic. DO NOT make it overly photorealistic; keep that perfect animated/stylized blend.
WEAPON: Her signature metallic blades are magically FLOATING in the air behind her to frame the shot beautifully.
CRITICAL CONSTRAINT: She is NOT holding a phone. Both of her hands are free. Do NOT include a smartphone in the image.

CRITICAL FRAMING:
- Aspect ratio is 5:7 vertical portrait framing.
- You MUST position Irelia high up in the top-center of the image to leave room at the bottom for UI text.
"""
    
    # 5 K-pop poses (mid/full shots)
    kpop_poses = [
        "ACTION: Striking a dynamic, high-fashion streetwear pose. Hands in her pockets, looking cool and confident. (Mid-body shot)",
        "ACTION: Doing a cute K-pop 'heart cheek' pose with one hand. (Mid-body shot)",
        "ACTION: A candid, stylish pose looking over her shoulder with a playful smile. (Mid-body shot)",
        "ACTION: A classic idol 'ending fairy' pose, pointing slightly at the camera with intense charisma. (Mid-body shot)",
        "ACTION: Sitting casually on a trendy studio block, adjusting her hat. (Mid-body shot)"
    ]
    
    # 5 Selfie-style poses (close-up portrait, as if taken from a tripod or by someone else very close)
    selfie_poses = [
        "ACTION: A very tight close-up portrait (selfie-style framing, but NO phone). She is giving a cute peace sign directly to the lens.",
        "ACTION: A close-up intimate portrait. She is resting her chin on her hand, looking softly into the camera.",
        "ACTION: A close-up playful shot. She is winking and blowing a kiss to the camera. (Selfie-style framing, NO phone).",
        "ACTION: A close-up dynamic portrait. She is reaching one hand out slightly toward the camera lens as if touching it.",
        "ACTION: A tight, high-angle close-up portrait, looking up playfully at the camera. Her floating blades frame her face perfectly."
    ]
    
    all_prompts = kpop_poses + selfie_poses
    
    for idx, specific_action in enumerate(all_prompts, start=1):
        final_path = OUT_DIR / f"irelia_premium_{idx:02d}.jpg"
        if final_path.exists():
            final_path.unlink()
            
        full_prompt = base_prompt + "\n" + specific_action
        
        max_attempts = 3
        backoff_sec = 6
        
        for attempt in range(1, max_attempts + 1):
            category = "K-pop Pose" if idx <= 5 else "Close-up Selfie Pose"
            print(f"Generating {category} Concept {idx}/10...", flush=True)
            try:
                response = client.models.generate_content(
                    model="gemini-3-pro-image-preview",
                    contents=[full_prompt, style_img],
                )
                
                success = False
                for part in response.parts:
                    if part.inline_data:
                        mime = part.inline_data.mime_type or "image/jpeg"
                        ext = {"image/png": "png", "image/jpeg": "jpg", "image/webp": "webp"}.get(mime, "jpg")
                        raw_path = OUT_DIR / f"raw_premium_{idx:02d}.{ext}"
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
