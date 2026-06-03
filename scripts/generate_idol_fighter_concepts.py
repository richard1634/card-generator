import sys
import time
from pathlib import Path
from google import genai
from PIL import Image

ROOT = Path(r"C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a")
API_KEY_PATH = ROOT / "api_key.txt"
OUT_DIR = ROOT / "irelia_idol_fighter_concepts"

# Using premium concept 03 as the core style anchor
STYLE_REF = Path(r"C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a\irelia_premium_kpop_concepts\raw_premium_03.jpg")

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
    
    print("Starting generation of 10 Idol/Fighter Concepts...", flush=True)
    
    base_prompt = """You are a visionary character artist and art director.
Input Image 1: STYLE AND OUTFIT REFERENCE. You MUST use the exact same premium art style (a beautiful blend of high-end 3D animation and realism) and the same Y2K NewJeans-style fashion outfit as this image. 

CREATE A BRAND NEW IMAGE FROM SCRATCH:
CHARACTER: Irelia from League of Legends (long dark flowing hair, sharp Ionian features).
THEME: A perfect balance between a glamorous K-pop Idol and a deadly magical fighter.
WEAPON: Her signature metallic blades are magically FLOATING in the air around her, ready for combat or simply framing her like stage props.

BACKGROUND/ENVIRONMENT: Highly creative and dynamic environments. DO NOT use boring interiors or house settings. Use incredible, atmospheric backgrounds (neon streets, concert stages, surreal fashion sets, ancient but modern dojos).

CRITICAL FRAMING:
- Aspect ratio is 5:7 vertical portrait framing.
- You MUST position Irelia high up in the top-center of the image to leave room at the bottom for UI text.
"""
    
    creative_scenarios = [
        "SCENARIO: She is walking down a rain-slicked cyberpunk neon street. Her floating blades are glowing brightly, reflecting the neon signs. She looks like a fierce fighter ready for action but dressed like an idol.",
        "SCENARIO: Performing a high-kicking dance move on a massive concert stage. Pyrotechnics are going off. Her floating blades orbit her like part of the choreography.",
        "SCENARIO: Standing triumphantly on top of a ruined skyscraper at sunset. Wind blowing her long hair and Y2K clothes. A cinematic, epic superhero/fighter shot.",
        "SCENARIO: A surreal high-fashion editorial shoot. She is suspended slightly in the air in a glowing white studio, her blades arranged perfectly symmetrically like angel wings behind her.",
        "SCENARIO: Backstage at a concert, but shadowy assassins are approaching. She casually looks over her shoulder, smiling, as her blades silently form a defensive shield.",
        "SCENARIO: In a hyper-modern, sleek glass training dojo. She is doing a beautiful, flowing martial arts kata. The movement looks like a delicate dance, but deadly.",
        "SCENARIO: A dynamic mid-air dash attack shot. She is lunging forward in a neon-lit subway station, blades pointing forward like a spear. Extreme motion blur.",
        "SCENARIO: Sitting on the hood of a futuristic sports car in a neon alleyway, acting like a casual street idol, but her blades are ominously hovering in the shadows.",
        "SCENARIO: A dramatic stadium performance in pouring rain. Spotlights hitting her as she commands her floating blades to strike downward.",
        "SCENARIO: A quiet, cinematic moment. She is standing in an ancient bamboo forest that is illuminated by holographic lights. She looks serene, balancing her idol fashion with her warrior spirit."
    ]
    
    for idx, specific_action in enumerate(creative_scenarios, start=1):
        final_path = OUT_DIR / f"irelia_idol_fighter_{idx:02d}.jpg"
        if final_path.exists():
            final_path.unlink()
            
        full_prompt = base_prompt + "\n" + specific_action
        
        max_attempts = 3
        backoff_sec = 6
        
        for attempt in range(1, max_attempts + 1):
            print(f"Generating Concept {idx}/10...", flush=True)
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
                        raw_path = OUT_DIR / f"raw_idol_fighter_{idx:02d}.{ext}"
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
