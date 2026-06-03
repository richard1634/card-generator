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
    print("Starting Strict-Pose Masterpiece Irelia in Vagabond Style generations via API...", flush=True)
    
    # We will generate 3 highly refined, ultra-sharp variations with a hyper-strict description of the pose
    # matching the reference image art-miyamoto-musashi-vagabond-v0-utuw08f148451.webp pixel-for-pixel in composition.
    
    # Variation 1: Extreme geometric matching of hand, vertical stem, leaf on left, flower at bottom
    prompt_v1 = (
        "An absolute masterpiece, hyper-realistic colored close-up portrait painting of the champion Irelia (League of Legends) "
        "as a wandering blade-dancer. In Takehiko Inoue's signature Vagabond colored watercolor and gouache book cover art style. "
        "EXACT GEOMETRIC POSE MATCH: Her head is looking straight at the viewer, tilted slightly. Her weathered, detailed hand "
        "is raised in front of her forehead. Her bent fingers, thumb, and index finger are holding the top of a thin green plant stem "
        "near her forehead. The green plant stem runs vertically straight down the center of her face, positioned directly in front of her nose "
        "and mouth. A single jagged green leaf grows from the stem on the left side of her face at eye level. A single small bright yellow "
        "dandelion flower is at the bottom of the stem, positioned at the bottom center. The hand and stem cast a soft, realistic "
        "watercolor shadow on her face. Her warm, sun-kissed detailed skin, deep expressive dark eyes filled with peaceful focus, "
        "and long wind-swept dark hair locks are rendered with crisp calligraphic black fude brush outlines. Masterful terracotta and "
        "ochre washes with rich purple and indigo shadows. Saturated, solid sky-blue background. High-fidelity 1024x1024."
    )
    
    # Variation 2: Similar strict pose but with highlighted water-color washes and delicate silver accessories
    prompt_v2 = (
        "A supreme masterpiece colored manga cover painting of the champion Irelia in Takehiko Inoue's Vagabond watercolor style. "
        "STRICT POSE MATCH: A close-up facial shot looking at the camera. Her hand is raised in front of her forehead, holding the top of "
        "a thin green wildflower stem. The green stem runs vertically down the middle of her face, directly in front of her nose and lips. "
        "A green jagged leaf grows to the left of her face at eye level. A single small yellow flower is at the bottom center of the stem. "
        "Long, wet dark hair strands frame her face with crisp, clean calligraphic ink outlines. Beautifully detailed facial structure, "
        "warm terracotta and ochre skin washes, and deep indigo hair shadows. Saturated, solid azure sky-blue background. 1024x1024."
    )
    
    # Variation 3: Deep emotional gaze & maximum linework detail on the hand and plant
    prompt_v3 = (
        "An iconic colored close-up portrait of the champion Irelia in Vagabond cover art style. "
        "STRICT COMPOSITION MATCH: Face looking straight at the viewer, head tilted slightly. Her hand is raised near her forehead, "
        "holding the top of a thin green plant stem. The stem runs vertically down the middle of her face, covering her nose and lips. "
        "A single green leaf grows on the left at eye level, and a small yellow blossom is at the bottom center of the stem. "
        "Intricate, razor-sharp details on her weathered hand, the plant stem, and the yellow flower. Warm terracotta watercolor washes "
        "on her face combined with highly defined black calligraphic outlines on her eyes, lips, and wind-swept hair locks. "
        "Vibrant, solid sky-blue background. Absolutely clean, zero muddy textures, zero blur, high fidelity illustration. 1024x1024."
    )
    
    print("--- Generating Strict Pose Irelia Variation 1 ---", flush=True)
    success1 = generate_image(prompt=prompt_v1, filename="irelia_vagabond_strict_v1")
    
    print("\n--- Generating Strict Pose Irelia Variation 2 ---", flush=True)
    success2 = generate_image(prompt=prompt_v2, filename="irelia_vagabond_strict_v2")
    
    print("\n--- Generating Strict Pose Irelia Variation 3 ---", flush=True)
    success3 = generate_image(prompt=prompt_v3, filename="irelia_vagabond_strict_v3")
    
    sys.exit(0 if (success1 and success2 and success3) else 1)

if __name__ == "__main__":
    main()
