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
    print("Starting targeted iterations of Irelia Climber Color V1 via API...", flush=True)
    
    # We are preserving the EXACT prompt structure of the successful 'irelia_climber_color_v1_01.jpg'
    # and only making very subtle, surgical adjustments to the hand pose, stem curve, and flower perspective.
    
    # Iteration 1: Slightly relaxed finger pose & gentle stem curve, flower tilted slightly towards chin
    prompt_iter1 = (
        "A masterpiece, hyper-realistic colored close-up portrait painting of the champion Irelia (League of Legends) "
        "as a wandering blade-dancer. Full vibrant color. The composition is a direct close-up face shot looking straight "
        "at the camera. She wears her traditional, elegant high-collar Ionian silk robes (no winter gear, no climbing clothes, "
        "no mountains, no snow, and no ice). Her face is perfectly clean. "
        "OFF-CENTER FLOWER GEOMETRY: Her elegant, detailed hand is raised near her temple with slightly relaxed, bent fingers, "
        "holding the top of a thin green plant stem. The stem hangs down with a very gentle, soft curve along the left side of "
        "her face (near her cheek/ear), keeping her nose, mouth, and the center of her face completely clear and fully visible. "
        "At the very bottom of the hanging stem, a single small bright yellow dandelion flower hangs upside-down near her jaw, "
        "tilted slightly towards her chin. The hand, curved stem, and tilted blossom cast a soft, realistic watercolor shadow on her cheek. "
        "THE CLINBER ART STYLE: In Shin-ichi Sakamoto's signature The Climber (Kokou no Hito) colored cover art style. "
        "Hypersharp technical pen outlines (0.05mm fineliner aesthetic) defining her features, hand, and dark hair locks. "
        "Highly saturated, warm terracotta and ochre skin washes blended with clean digital airbrush shading. "
        "Framed by floating shattered geometric shards of pristine, dark-reflective glass. Absolutely no music sheets or music notes. "
        "Solid, saturated, clean deep-blue background. High fidelity 1024x1024."
    )
    
    # Iteration 2: Hand positioned slightly lower near cheekbone, shorter stem, flower hovering next to jawline
    prompt_iter2 = (
        "A masterpiece, hyper-realistic colored close-up portrait painting of the champion Irelia (League of Legends) "
        "as a wandering blade-dancer. Full vibrant color. The composition is a direct close-up face shot looking straight "
        "at the camera. She wears her traditional, elegant high-collar Ionian silk robes (no winter gear, no climbing clothes, "
        "no mountains, no snow, and no ice). Her face is perfectly clean. "
        "OFF-CENTER FLOWER GEOMETRY: Her elegant, detailed hand is raised slightly lower, resting near her cheekbone, holding the thin "
        "green plant stem a bit further down. This shortens the hanging stem, placing the single small bright yellow dandelion flower "
        "so it hangs upside-down, hovering beautifully right next to her left jawline at a slight, elegant angle. Her nose, mouth, "
        "and center of her face remain completely clear and fully visible. The hand and stem cast a soft, realistic watercolor shadow on her cheek. "
        "THE CLINBER ART STYLE: In Shin-ichi Sakamoto's signature The Climber (Kokou no Hito) colored cover art style. "
        "Hypersharp technical pen outlines (0.05mm fineliner aesthetic) defining her features, hand, and dark hair locks. "
        "Highly saturated, warm terracotta and ochre skin washes blended with clean digital airbrush shading. "
        "Framed by floating shattered geometric shards of pristine, dark-reflective glass. Absolutely no music sheets or music notes. "
        "Solid, saturated, clean deep-blue background. High fidelity 1024x1024."
    )
    
    # Iteration 3: Hand held slightly more forward in foreground, creating depth-of-field perspective
    prompt_iter3 = (
        "A masterpiece, hyper-realistic colored close-up portrait painting of the champion Irelia (League of Legends) "
        "as a wandering blade-dancer. Full vibrant color. The composition is a direct close-up face shot looking straight "
        "at the camera. She wears her traditional, elegant high-collar Ionian silk robes (no winter gear, no climbing clothes, "
        "no mountains, no snow, and no ice). Her face is perfectly clean. "
        "OFF-CENTER FLOWER GEOMETRY: Her elegant, detailed hand is positioned slightly more forward in the foreground near her temple, "
        "creating a beautiful depth-of-field perspective. She holds the top of the thin green plant stem in sharp, hyper-detailed focus. "
        "The stem hangs vertically down in the foreground along the left side of her face, with the single small bright yellow dandelion flower "
        "hanging upside-down near her jaw, appearing slightly larger and more three-dimensional in the frame. Her nose, mouth, and center of "
        "her face remain completely clear and fully visible. The hand and stem cast a soft, realistic watercolor shadow on her cheek. "
        "THE CLINBER ART STYLE: In Shin-ichi Sakamoto's signature The Climber (Kokou no Hito) colored cover art style. "
        "Hypersharp technical pen outlines (0.05mm fineliner aesthetic) defining her features, hand, and dark hair locks. "
        "Highly saturated, warm terracotta and ochre skin washes blended with clean digital airbrush shading. "
        "Framed by floating shattered geometric shards of pristine, dark-reflective glass. Absolutely no music sheets or music notes. "
        "Solid, saturated, clean deep-blue background. High fidelity 1024x1024."
    )
    
    print("--- Generating Irelia Climber Iteration 1 (Gentle Curve) ---", flush=True)
    success1 = generate_image(prompt=prompt_iter1, filename="irelia_climber_iter1")
    
    print("\n--- Generating Irelia Climber Iteration 2 (Hovering Flower) ---", flush=True)
    success2 = generate_image(prompt=prompt_iter2, filename="irelia_climber_iter2")
    
    print("\n--- Generating Irelia Climber Iteration 3 (Foreground Depth) ---", flush=True)
    success3 = generate_image(prompt=prompt_iter3, filename="irelia_climber_iter3")
    
    sys.exit(0 if (success1 and success2 and success3) else 1)

if __name__ == "__main__":
    main()
