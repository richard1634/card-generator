import sys
import os
from pathlib import Path
from google import genai

WORKSPACE_DIR = Path(r"C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a")
API_KEY_PATH = WORKSPACE_DIR / "api_key.txt"
OUTPUT_DIR = WORKSPACE_DIR / "generated_outputs"
MODEL_NAME = "gemini-3-pro-image-preview"

def generate_image(prompt: str, filename: str) -> bool:
    """Generates an image based on the prompt and saves it to the output folder."""
    OUTPUT_DIR.mkdir(exist_ok=True, parents=True)
    
    if not API_KEY_PATH.exists():
        print(f"ERROR: API key file not found at: {API_KEY_PATH}", file=sys.stderr)
        return False
        
    # Read API Key
    api_key = API_KEY_PATH.read_text(encoding="utf-8").strip()
    
    # Initialize the official GenAI Client using the user's API key
    client = genai.Client(api_key=api_key)
    
    print(f"Sending prompt to {MODEL_NAME}...")
    print(f"Prompt: {prompt}\n", flush=True)
    
    try:
        # Call the Google GenAI model
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt,
        )
        
        saved = False
        for idx, part in enumerate(response.parts):
            if part.inline_data:
                save_path = OUTPUT_DIR / f"{filename}_{idx+1:02d}.jpg"
                save_path.write_bytes(part.inline_data.data)
                print(f"Success! Image saved to: {save_path.resolve()}", flush=True)
                saved = True
                break
                
        if not saved:
            print("WARNING: Response completed but no image bytes were found.", file=sys.stderr, flush=True)
            return False
            
    except Exception as e:
        print(f"ERROR during image generation: {e}", file=sys.stderr, flush=True)
        return False
        
    return True

def main():
    print("Starting Batch 9 of style-pure Irelia Climber iterations (Iter 32 Base, Irelia Tiara Headgear restored)...", flush=True)
    
    # We are iterating directly off 'irelia_climber_iter32_01.jpg' (the perfect large foreground flower baseline):
    # - High-collar blue and red Ionian silk robes (no heavy battle armor pauldrons).
    # - Solid cover backgrounds (deep blue and deep teal).
    # - Floating shattered geometric shards of reflective glass.
    # - Extreme foreground perspective: hand closer to the camera, dandelion significantly larger.
    # - Added: her iconic silver Ionian tiara headpiece nestled beautifully in her dark flowing locks to perfectly capture her champion identity as Irelia.
    
    # Iteration 37: Left temple curve, foreground flower + Silver Tiara (Robe Match, Restored Style)
    prompt_iter37 = (
        "A masterpiece, hyper-realistic colored close-up portrait painting of the champion Irelia (League of Legends) "
        "as a wandering blade-dancer. Full vibrant color. The composition is a direct close-up face shot looking straight "
        "at the camera. She wears her traditional, elegant high-collar blue and red Ionian silk robes—sleek and lightweight, "
        "with absolutely no battle armor, no chestplates, no pauldrons, no winter gear, and no climbing clothes. Her face is perfectly clean. "
        "SIGNATURE TIARA: She wears her iconic, elegant silver metal tiara headpiece nestled beautifully in her dark flowing hair locks, "
        "featuring a sharp, downward-pointing central V-crest on her forehead and sweeping, aerodynamic silver metal wing points "
        "framing the sides of her head above her ears, making her instantly recognizable as the champion Irelia. "
        "FOREGROUND PERSPECTIVE GEOMETRY: Her elegant, detailed hand is positioned in the extreme foreground, very close to the camera lens. "
        "She holds the top of a thin green plant stem. The stem hangs down along the left side of the frame in the foreground, with the single "
        "bright yellow dandelion flower hanging upside-down near her jawline, appearing significantly larger, highly detailed, and three-dimensional "
        "in the extreme foreground. This creates a dramatic depth-of-field perspective where the foreground hand and large flower cast soft, "
        "realistic watercolor shadows on her cheek, while Irelia's beautiful, serene face remains in sharp, clear close-up focus in the midground, "
        "looking straight at the viewer. "
        "THE CLINBER ART STYLE: In Shin-ichi Sakamoto's signature The Climber (Kokou no Hito) colored cover art style. "
        "Hypersharp technical pen outlines (0.05mm fineliner aesthetic) defining her features, hand, and dark hair locks. "
        "Highly saturated, warm terracotta and ochre skin washes blended with clean digital airbrush shading. "
        "Framed by floating shattered geometric shards of pristine, dark-reflective glass. Absolutely no music sheets or music notes. "
        "Solid, saturated, clean deep-blue background. High fidelity 1024x1024."
    )
    
    # Iteration 38: Mirrored right-cheek pose, foreground flower + Silver Tiara (Robe Match, Restored Style)
    prompt_iter38 = (
        "A masterpiece, hyper-realistic colored close-up portrait painting of the champion Irelia (League of Legends) "
        "as a wandering blade-dancer. Full vibrant color. The composition is a direct close-up face shot looking straight "
        "at the camera. She wears her traditional, elegant high-collar blue and red Ionian silk robes—sleek and lightweight, "
        "with absolutely no battle armor, no chestplates, no pauldrons, no winter gear, and no climbing clothes. Her face is perfectly clean. "
        "SIGNATURE TIARA: She wears her iconic, elegant silver metal tiara headpiece nestled beautifully in her dark flowing hair locks, "
        "featuring a sharp, downward-pointing central V-crest on her forehead and sweeping, aerodynamic silver metal wing points "
        "framing the sides of her head above her ears, making her instantly recognizable as the champion Irelia. "
        "FOREGROUND PERSPECTIVE GEOMETRY: Her elegant, detailed hand is positioned in the extreme foreground, very close to the camera lens "
        "on the right side of the frame. She holds the top of a thin green plant stem. The stem hangs down vertically in the foreground along "
        "the right side of her face, with the single bright yellow dandelion flower hanging upside-down near her right jawline, appearing "
        "significantly larger, highly detailed, and three-dimensional in the extreme foreground. This creates a beautiful depth-of-field perspective "
        "where the foreground hand and large flower cast soft, realistic watercolor shadows on her cheek, while Irelia's serene face remains in "
        "sharp, clear close-up focus in the midground, looking straight at the viewer. "
        "THE CLINBER ART STYLE: In Shin-ichi Sakamoto's signature The Climber (Kokou no Hito) colored cover art style. "
        "Hypersharp technical pen outlines (0.05mm fineliner aesthetic) defining her features, hand, and dark hair locks. "
        "Highly saturated, warm terracotta and ochre skin washes blended with clean digital airbrush shading. "
        "Framed by floating shattered geometric shards of pristine, dark-reflective glass. Absolutely no music sheets or music notes. "
        "Solid, saturated, clean deep-blue background. High fidelity 1024x1024."
    )
    
    # Iteration 39: Foreground flower, curved stem + Silver Tiara (Deep Teal Backdrop)
    prompt_iter39 = (
        "A masterpiece, hyper-realistic colored close-up portrait painting of the champion Irelia (League of Legends) "
        "as a wandering blade-dancer. Full vibrant color. The composition is a direct close-up face shot looking straight "
        "at the camera. She wears her traditional, elegant high-collar blue and red Ionian silk robes—sleek and lightweight, "
        "with absolutely no battle armor, no chestplates, no pauldrons, no winter gear, and no climbing clothes. Her face is perfectly clean. "
        "SIGNATURE TIARA: She wears her iconic, elegant silver metal tiara headpiece nestled beautifully in her dark flowing hair locks, "
        "featuring a sharp, downward-pointing central V-crest on her forehead and sweeping, aerodynamic silver metal wing points "
        "framing the sides of her head above her ears, making her instantly recognizable as the champion Irelia. "
        "FOREGROUND PERSPECTIVE GEOMETRY: Her elegant, detailed hand is positioned in the extreme foreground, very close to the camera lens. "
        "She holds the top of a thin green plant stem. The stem hangs down along the left side of the frame in the foreground, with the single "
        "bright yellow dandelion flower hanging upside-down near her jawline, appearing significantly larger, highly detailed, and three-dimensional "
        "in the extreme foreground. This creates a dramatic depth-of-field perspective where the foreground hand and large flower cast soft, "
        "realistic watercolor shadows on her cheek, while Irelia's beautiful, serene face remains in sharp, clear close-up focus in the midground, "
        "looking straight at the viewer. "
        "THE CLINBER ART STYLE: In Shin-ichi Sakamoto's signature The Climber (Kokou no Hito) colored cover art style. "
        "Hypersharp technical pen outlines (0.05mm fineliner aesthetic) defining her features, hand, and dark hair locks. "
        "Highly saturated, warm terracotta and ochre skin washes blended with clean digital airbrush shading. "
        "Framed by floating shattered geometric shards of pristine, dark-reflective glass. Absolutely no music sheets or music notes. "
        "Solid, saturated, clean deep teal background. High fidelity 1024x1024."
    )
    
    # Iteration 40: Double-crested Wing Tiara + Foreground large flower & robes
    prompt_iter40 = (
        "A masterpiece, hyper-realistic colored close-up portrait painting of the champion Irelia (League of Legends) "
        "as a wandering blade-dancer. Full vibrant color. The composition is a direct close-up face shot looking straight "
        "at the camera. She wears her traditional, elegant high-collar blue and red Ionian silk robes—sleek and lightweight, "
        "with absolutely no battle armor, no chestplates, no pauldrons, no winter gear, and no climbing clothes. Her face is perfectly clean. "
        "SIGNATURE TIARA: She wears her iconic silver metal blade-dancer tiara headcrest nestled in her dark flowing hair: a prominent "
        "forehead silver band with sharp downward point between her eyes, and large, beautifully crafted sweeping silver wing crests framing the sides "
        "of her head above her ears. "
        "FOREGROUND PERSPECTIVE GEOMETRY: Her elegant, detailed hand is positioned in the extreme foreground, very close to the camera lens. "
        "She holds the top of a thin green plant stem. The stem hangs down along the left side of the frame in the foreground, with the single "
        "bright yellow dandelion flower hanging upside-down near her jawline, appearing significantly larger, highly detailed, and three-dimensional "
        "in the extreme foreground. This creates a dramatic depth-of-field perspective where the foreground hand and large flower cast soft, "
        "realistic watercolor shadows on her cheek, while Irelia's beautiful, serene face remains in sharp, clear close-up focus in the midground, "
        "looking straight at the viewer. "
        "THE CLINBER ART STYLE: In Shin-ichi Sakamoto's signature The Climber (Kokou no Hito) colored cover art style. "
        "Hypersharp technical pen outlines (0.05mm fineliner aesthetic) defining her features, hand, and dark hair locks. "
        "Highly saturated, warm terracotta and ochre skin washes blended with clean digital airbrush shading. "
        "Framed by floating shattered geometric shards of pristine, dark-reflective glass. Absolutely no music sheets or music notes. "
        "Solid, saturated, clean deep-blue background. High fidelity 1024x1024."
    )
    
    # Iteration 41: Lower chin framing foreground flower + Silver Tiara & robes
    prompt_iter41 = (
        "A masterpiece, hyper-realistic colored close-up portrait painting of the champion Irelia (League of Legends) "
        "as a wandering blade-dancer. Full vibrant color. The composition is a direct close-up face shot looking straight "
        "at the camera. She wears her traditional, elegant high-collar blue and red Ionian silk robes—sleek and lightweight, "
        "with absolutely no battle armor, no chestplates, no pauldrons, no winter gear, and no climbing clothes. Her face is perfectly clean. "
        "SIGNATURE TIARA: She wears her iconic, elegant silver metal tiara headpiece nestled beautifully in her dark flowing hair locks, "
        "featuring a sharp, downward-pointing central V-crest on her forehead and sweeping, aerodynamic silver metal wing points "
        "framing the sides of her head above her ears, making her instantly recognizable as the champion Irelia. "
        "FOREGROUND PERSPECTIVE GEOMETRY: Her elegant, detailed hand is positioned lower, raised gently near her left jaw in the foreground, "
        "holding the thin green plant stem from the bottom. The stem curves slightly, allowing the single small bright yellow dandelion flower "
        "to hang upside-down just below her chin, appearing significantly larger, highly detailed, and three-dimensional in the extreme foreground, "
        "framing her lips from below while keeping her nose and central face completely clear and fully visible. This creates a dramatic "
        "depth-of-field perspective where the foreground hand and large flower cast soft shadows on her chin, while Irelia's serene face remains "
        "in sharp, clear close-up focus in the midground, looking straight at the viewer. "
        "THE CLINBER ART STYLE: In Shin-ichi Sakamoto's signature The Climber (Kokou no Hito) colored cover art style. "
        "Hypersharp technical pen outlines (0.05mm fineliner aesthetic) defining her features, hand, and dark hair locks. "
        "Highly saturated, warm terracotta and ochre skin washes blended with clean digital airbrush shading. "
        "Framed by floating shattered geometric shards of pristine, dark-reflective glass. Absolutely no music sheets or music notes. "
        "Solid, saturated, clean deep-blue background. High fidelity 1024x1024."
    )
    
    print("--- Generating Irelia Climber Iteration 37 (Tiara Restored, Large Foreground Flower) ---", flush=True)
    success37 = generate_image(prompt=prompt_iter37, filename="irelia_climber_iter37")
    
    print("\n--- Generating Irelia Climber Iteration 38 (Tiara Restored, Right Cheek Grip) ---", flush=True)
    success38 = generate_image(prompt=prompt_iter38, filename="irelia_climber_iter38")
    
    print("\n--- Generating Irelia Climber Iteration 39 (Tiara Restored, Curved Teal) ---", flush=True)
    success39 = generate_image(prompt=prompt_iter39, filename="irelia_climber_iter39")
    
    print("\n--- Generating Irelia Climber Iteration 40 (Double Crested Tiara, Large Flower) ---", flush=True)
    success40 = generate_image(prompt=prompt_iter40, filename="irelia_climber_iter40")
    
    print("\n--- Generating Irelia Climber Iteration 41 (Tiara Restored, Chin Frame Grip) ---", flush=True)
    success41 = generate_image(prompt=prompt_iter41, filename="irelia_climber_iter41")
    
    sys.exit(0 if (success37 and success38 and success39 and success40 and success41) else 1)

if __name__ == "__main__":
    main()
