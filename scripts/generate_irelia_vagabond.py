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
    print("Starting Irelia in Vagabond Watercolor Style generations via API...", flush=True)
    
    # Variation 1: Direct translation of the reference pose (holding yellow dandelion stem, solid sky blue background)
    prompt_v1 = (
        "A masterpiece, hyper-realistic colored close-up portrait painting of the champion Irelia (from League of Legends) "
        "as a wandering blade-dancer. She has warm, detailed, sun-kissed skin with realistic highlights, "
        "expressive, intense dark eyes, and long flowing dark hair framing her face. "
        "Her delicate, detailed hand is holding a thin green wildflower stem with a single green leaf and a small yellow "
        "dandelion flower in front of her face, mimicking the iconic Miyamoto Musashi pose. "
        "In Takehiko Inoue's signature Vagabond colored watercolor and gouache book cover art style. "
        "Masterful watercolor washes combined with crisp, clean, dark calligraphic ink outlines defining her eyes, facial "
        "structure, hand, and hair locks. Strong lighting with bright highlights on her nose and hand, "
        "and deep painterly shadows. Solid, saturated, vibrantly clean sky-blue background. 1024x1024."
    )
    
    # Variation 2: Dynamic gaze with flowing hair locks & silver-accented blade dancer gear
    prompt_v2 = (
        "A breathtaking colored manga cover painting of Irelia (from League of Legends) in Takehiko Inoue's "
        "Vagabond watercolor art style. Close-up portrait, she is holding a green wildflower stem with a small yellow flower blossom "
        "near her face. Her expression is one of calm, serene focus. Long, detailed windblown dark hair with sharp ink outlines. "
        "Earthy watercolor skin washes, combined with crisp black ink linework defining her facial features. "
        "Subtle silver hair ornament accents. Saturated, solid sky-blue background. Masterpiece quality illustration. 1024x1024."
    )
    
    # Variation 3: Warm ochre lighting & high-contrast painterly textures
    prompt_v3 = (
        "An iconic colored close-up portrait painting of the champion Irelia in Vagabond cover art style. "
        "The composition shows her looking directly at the camera, holding a single green leaf stem. "
        "Warm, rich terracotta and ochre watercolor skin washes, combined with highly defined black calligraphic outlines "
        "on her expressive dark eyes, lips, and hair. Deep, rich watercolor shadows. "
        "Vibrant, solid, saturated clear sky-blue background. Absolutely crisp details, zero muddy textures, "
        "zero blur, masterpiece illustration. 1024x1024."
    )
    
    print("--- Generating Irelia Vagabond Variation 1 ---", flush=True)
    success1 = generate_image(prompt=prompt_v1, filename="irelia_vagabond_v1")
    
    print("\n--- Generating Irelia Vagabond Variation 2 ---", flush=True)
    success2 = generate_image(prompt=prompt_v2, filename="irelia_vagabond_v2")
    
    print("\n--- Generating Irelia Vagabond Variation 3 ---", flush=True)
    success3 = generate_image(prompt=prompt_v3, filename="irelia_vagabond_v3")
    
    sys.exit(0 if (success1 and success2 and success3) else 1)

if __name__ == "__main__":
    main()
