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
    print("Starting Batch 2 of targeted iterations for Irelia Climber Color V1...", flush=True)
    
    # We are preserving the EXACT prompt structure of the successful 'irelia_climber_color_v1_01.jpg'
    # and only making very subtle, surgical adjustments to the hand pose, stem curve, and flower perspective.
    
    # Iteration 4: Right-Side Cheek Mirror/Serene Tilt
    prompt_iter4 = (
        "A masterpiece, hyper-realistic colored close-up portrait painting of the champion Irelia (League of Legends) "
        "as a wandering blade-dancer. Full vibrant color. The composition is a direct close-up face shot looking straight "
        "at the camera. She wears her traditional, elegant high-collar Ionian silk robes (no winter gear, no climbing clothes, "
        "no mountains, no snow, and no ice). Her face is perfectly clean. "
        "OFF-CENTER FLOWER GEOMETRY: Her elegant, detailed hand is raised near her right temple, holding the top of a thin green plant stem "
        "off-center, to the right side of her face. The stem hangs vertically down along the right side of her face (near her cheek/ear), "
        "keeping her nose, mouth, and the center of her face completely clear and fully visible. At the very bottom of the hanging stem, "
        "a single small bright yellow dandelion flower hangs upside-down near her right jawline, tilted slightly. The hand and stem cast "
        "a soft, realistic watercolor shadow on her cheek. "
        "THE CLINBER ART STYLE: In Shin-ichi Sakamoto's signature The Climber (Kokou no Hito) colored cover art style. "
        "Hypersharp technical pen outlines (0.05mm fineliner aesthetic) defining her features, hand, and dark hair locks. "
        "Highly saturated, warm terracotta and ochre skin washes blended with clean digital airbrush shading. "
        "Framed by floating shattered geometric shards of pristine, dark-reflective glass. Absolutely no music sheets or music notes. "
        "Solid, saturated, clean deep-blue background. High fidelity 1024x1024."
    )
    
    # Iteration 5: High Foreground Temple/Floating Focus
    prompt_iter5 = (
        "A masterpiece, hyper-realistic colored close-up portrait painting of the champion Irelia (League of Legends) "
        "as a wandering blade-dancer. Full vibrant color. The composition is a direct close-up face shot looking straight "
        "at the camera. She wears her traditional, elegant high-collar Ionian silk robes (no winter gear, no climbing clothes, "
        "no mountains, no snow, and no ice). Her face is perfectly clean. "
        "OFF-CENTER FLOWER GEOMETRY: Her elegant, detailed hand is raised high near the upper left corner of the frame, holding the top "
        "of a slightly longer, thin green plant stem. The stem hangs down diagonally along the outer edge of her left cheek, "
        "keeping her nose, mouth, and the center of her face completely clear and fully visible. At the very bottom of the hanging stem, "
        "a single small bright yellow dandelion flower hangs upside-down near her lower left jawline, creating a beautiful framing effect. "
        "The hand and stem cast a soft, realistic watercolor shadow on her cheek. "
        "THE CLINBER ART STYLE: In Shin-ichi Sakamoto's signature The Climber (Kokou no Hito) colored cover art style. "
        "Hypersharp technical pen outlines (0.05mm fineliner aesthetic) defining her features, hand, and dark hair locks. "
        "Highly saturated, warm terracotta and ochre skin washes blended with clean digital airbrush shading. "
        "Framed by floating shattered geometric shards of pristine, dark-reflective glass. Absolutely no music sheets or music notes. "
        "Solid, saturated, clean deep-blue background. High fidelity 1024x1024."
    )
    
    # Iteration 6: Close-up Hand-Framed Chin/Delicate Grip
    prompt_iter6 = (
        "A masterpiece, hyper-realistic colored close-up portrait painting of the champion Irelia (League of Legends) "
        "as a wandering blade-dancer. Full vibrant color. The composition is a direct close-up face shot looking straight "
        "at the camera. She wears her traditional, elegant high-collar Ionian silk robes (no winter gear, no climbing clothes, "
        "no mountains, no snow, and no ice). Her face is perfectly clean. "
        "OFF-CENTER FLOWER GEOMETRY: Her elegant, detailed hand is positioned lower, raised gently near her left jaw, holding the thin "
        "green plant stem from the bottom. The stem curves slightly, allowing the single small bright yellow dandelion flower to hang "
        "upside-down just below her chin, framing her lips from below while keeping her nose and central face completely clear and fully visible. "
        "The hand and curved stem cast a soft, realistic watercolor shadow on her cheek and chin. "
        "THE CLINBER ART STYLE: In Shin-ichi Sakamoto's signature The Climber (Kokou no Hito) colored cover art style. "
        "Hypersharp technical pen outlines (0.05mm fineliner aesthetic) defining her features, hand, and dark hair locks. "
        "Highly saturated, warm terracotta and ochre skin washes blended with clean digital airbrush shading. "
        "Framed by floating shattered geometric shards of pristine, dark-reflective glass. Absolutely no music sheets or music notes. "
        "Solid, saturated, clean deep-blue background. High fidelity 1024x1024."
    )
    
    print("--- Generating Irelia Climber Iteration 4 (Right-Side Mirror) ---", flush=True)
    success4 = generate_image(prompt=prompt_iter4, filename="irelia_climber_iter4")
    
    print("\n--- Generating Irelia Climber Iteration 5 (High Floating Focus) ---", flush=True)
    success5 = generate_image(prompt=prompt_iter5, filename="irelia_climber_iter5")
    
    print("\n--- Generating Irelia Climber Iteration 6 (Chin Frame Grip) ---", flush=True)
    success6 = generate_image(prompt=prompt_iter6, filename="irelia_climber_iter6")
    
    sys.exit(0 if (success4 and success5 and success6) else 1)

if __name__ == "__main__":
    main()
