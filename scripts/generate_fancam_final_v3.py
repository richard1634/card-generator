import sys
import time
from pathlib import Path
from google import genai
from PIL import Image

ROOT = Path(r"C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a")
API_KEY_PATH = ROOT / "api_key.txt"
OUT_DIR = ROOT / "irelia_fancam_final_cgi"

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
    
    print("Starting generation of 10 CGI Fancam Concepts (No Text)...", flush=True)
    
    base_prompt = """You are a master 3D character artist for high-end League of Legends cinematics, acting as a K-pop fancam director.
CREATE A BRAND NEW IMAGE FROM SCRATCH USING ONLY THIS TEXT PROMPT. DO NOT COPY ANY EXISTING PHOTOS.

CRITICAL CHARACTER LIKENESS: Irelia from League of Legends. She has incredibly long, straight, flowing dark hair and distinct, beautiful Ionian facial features.
CRITICAL STYLE: Extremely high-end, hyper-realistic 3D CGI Animation. It must look exactly like a blockbuster video game cinematic (like a League of Legends "Awaken" or "Warriors" cinematic). The lighting, clothing textures, and rendering should be incredibly realistic, BUT she must clearly look like a beautifully stylized 3D animated character model. DO NOT make her look like a real human being. Avoid photorealism on her face.
CLOTHING: Trendy, creative Y2K streetwear inspired by modern K-pop. Think baggy jeans, cool layered streetwear, trendy crop tops, chunky sneakers, and maybe a cute beanie or bunny hat. 
BACKGROUND/VIBE: A bright, colorful, pastel K-pop music show stage. Highly energetic, joyful, and cute performance atmosphere. Shallow depth of field (fancam style).
EXPRESSION: Happy, performing, and radiant. Beautiful 3D animated smile.
WEAPON: Her signature metallic blades are magically FLOATING in the air behind her like shiny stage props.

CRITICAL NEGATIVE PROMPT: DO NOT include any text, letters, words, logos, or watermarks anywhere in the image. The image must be completely text-free. DO NOT make it a photograph of a real human.

CRITICAL FRAMING:
- Aspect ratio is 5:7 vertical portrait framing.
- Position Irelia high up in the top-center of the image to leave room at the bottom for UI text.
"""
    
    scenarios = [
        "POSE: Doing a cute 'heart cheek' pose while looking directly into the camera lens with a joyful smile.",
        "POSE: Mid-dance choreography, throwing a peace sign playfully toward the camera. Her long hair is swooping beautifully.",
        "POSE: A classic 'ending fairy' shot. She is breathing slightly heavy after a routine, smiling and winking at the camera.",
        "POSE: Pointing playfully at the camera with a big, bright smile, one hand on her hip.",
        "POSE: Leaning slightly forward, reaching one hand out toward the fancam lens as if interacting with the viewer.",
        "POSE: Doing a dynamic high-energy dance move, looking incredibly happy.",
        "POSE: A tight close-up fancam shot, she is laughing beautifully.",
        "POSE: Looking over her shoulder at the camera during a choreography spin.",
        "POSE: Doing a cute salute to the camera, smiling with her eyes.",
        "POSE: Both hands resting on her cheeks in a cute surprised idol pose."
    ]
    
    for idx, specific_action in enumerate(scenarios, start=1):
        final_path = OUT_DIR / f"irelia_fancam_cgi_{idx:02d}.jpg"
        if final_path.exists():
            final_path.unlink()
            
        full_prompt = base_prompt + "\n" + specific_action
        
        max_attempts = 3
        backoff_sec = 6
        
        for attempt in range(1, max_attempts + 1):
            print(f"Generating CGI Fancam Concept {idx}/10...", flush=True)
            try:
                response = client.models.generate_content(
                    model="gemini-3-pro-image-preview",
                    contents=[full_prompt],
                )
                
                success = False
                for part in response.parts:
                    if part.inline_data:
                        mime = part.inline_data.mime_type or "image/jpeg"
                        ext = {"image/png": "png", "image/jpeg": "jpg", "image/webp": "webp"}.get(mime, "jpg")
                        raw_path = OUT_DIR / f"raw_fancam_cgi_{idx:02d}.{ext}"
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
