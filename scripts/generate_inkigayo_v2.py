import sys
import time
from pathlib import Path
from google import genai
from PIL import Image

ROOT = Path(r"C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a")
API_KEY_PATH = ROOT / "api_key.txt"
OUT_DIR = ROOT / "irelia_inkigayo_v2"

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
    
    print("Starting generation of 5 Inkigayo V2 Concepts...", flush=True)
    
    base_prompt = """You are a master K-pop photographer.
CREATE A BRAND NEW IMAGE FROM SCRATCH:

SUBJECT: Irelia from League of Legends (very long flowing straight dark hair, beautiful Ionian facial features).
STYLE: Extremely high-end, hyper-realistic music show stage photography (fancam style). Shot on an 85mm lens at f/1.4 for beautiful background blur. Real skin texture, natural bright lighting. CRITICAL: It MUST look like a real, high-quality photograph. DO NOT make it look like AI art, a 3D render, or a painting.
EXPRESSION: Extremely happy, bright, and cheerful. She is smiling widely, showing her teeth, radiating joyful stage energy.
OUTFIT (CRITICAL TO MATCH EXACTLY): She is wearing a distressed light blue denim baseball cap over a gray hoodie with black star patterns. An oversized white long-sleeve sweatshirt with a cartoon graphic on the front. A chunky silver bunny necklace. Large blue hoop earrings. Tiny silver star makeup gems near her eye. A stage headset microphone on her cheek.
BACKGROUND: A bright, out-of-focus pastel pink, blue, and purple music show stage (like Inkigayo) with bright, flattering stage lighting.
WEAPON: Her signature metallic blades are magically FLOATING in the air behind her, acting like shiny, beautiful stage props that match the performance aesthetic.

CRITICAL FRAMING:
- Aspect ratio is 5:7 vertical portrait framing.
- You MUST position Irelia high up in the top-center of the image to leave room at the bottom for UI text.
"""
    
    scenarios = [
        "POSE: Pointing playfully at the camera lens with one hand, the other hand on her hip. Wide, genuine smile.",
        "POSE: Doing a cute 'heart cheek' pose with both hands pressing into her cheeks. Smiling brightly with her eyes squinting slightly in joy.",
        "POSE: Mid-dance choreography. She is looking back over her shoulder at the camera with a huge, radiant smile and a playful wink.",
        "POSE: A classic 'ending fairy' shot. Both hands are raised making peace signs near her face. She is breathing slightly heavy, smiling beautifully at the lens.",
        "POSE: Leaning slightly forward toward the camera, blowing a cute kiss with one hand. Incredibly happy and energetic."
    ]
    
    for idx, specific_action in enumerate(scenarios, start=1):
        final_path = OUT_DIR / f"irelia_inkigayo_v2_{idx:02d}.jpg"
        if final_path.exists():
            final_path.unlink()
            
        full_prompt = base_prompt + "\n" + specific_action
        
        max_attempts = 3
        backoff_sec = 6
        
        for attempt in range(1, max_attempts + 1):
            print(f"Generating Inkigayo Concept {idx}/5...", flush=True)
            try:
                # Deliberately NOT passing the image to force pose variety and focus purely on the hyper-detailed text prompt.
                response = client.models.generate_content(
                    model="gemini-3-pro-image-preview",
                    contents=[full_prompt],
                )
                
                success = False
                for part in response.parts:
                    if part.inline_data:
                        mime = part.inline_data.mime_type or "image/jpeg"
                        ext = {"image/png": "png", "image/jpeg": "jpg", "image/webp": "webp"}.get(mime, "jpg")
                        raw_path = OUT_DIR / f"raw_inkigayo_v2_{idx:02d}.{ext}"
                        raw_path.write_bytes(part.inline_data.data)
                        
                        crop_to_5x7(raw_path, final_path)
                        print(f"Successfully generated concept {idx} at: {final_path.name}", flush=True)
                        success = True
                        break
                        
                if success:
                    if idx < 5:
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
