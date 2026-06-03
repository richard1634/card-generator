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
    print("Starting Colored Watercolor Vagabond Style close-up generations via API...", flush=True)
    
    # We will generate 3 highly refined variations matching the exact color, composition, and linework
    # of the provided reference image (art-miyamoto-musashi-vagabond-v0-utuw08f148451.webp)
    
    # Variation 1: Direct match of the reference art (holding green plant stem/leaf & yellow flower, sky blue background)
    prompt_v1 = (
        "A masterpiece, hyper-realistic colored close-up portrait painting of a samurai ronin (Miyamoto Musashi). "
        "The character has warm, detailed, tanned skin with realistic folds, minor scars, and deep brown eyes filled with a peaceful focus. "
        "His weathered, detailed hand is holding a delicate green plant stem with a single jagged green leaf and a small yellow flower "
        "in front of his face. Detailed wet, dark hair strands framing his face, and a highly detailed stubble and beard. "
        "In Takehiko Inoue's signature Vagabond watercolor book cover art style. Masterful watercolor and gouache painterly washes, "
        "combined with crisp, clean, dark calligraphic ink outlines. Strong lighting with bright peach highlights on the nose and hand, "
        "and deep brown and purple shadows. Solid, saturated, vibrantly clean sky-blue background. 1024x1024."
    )
    
    # Variation 2: Strong Ochre Shading & Dynamic Ink Outlines
    prompt_v2 = (
        "A breathtaking, highly detailed colored manga cover painting of a samurai ronin. "
        "The character has warm terracotta and ochre skin tones with realistic highlights. "
        "His hand is raised near his forehead, gently touching a green wildflower stem with a yellow blossom. "
        "Beautiful, crisp ink outlines define the facial features, dark eyes, and individual beard hairs. "
        "Expert watercolor textures with hard-edged shadows, blending warm skin tones with rich purple hair shadows. "
        "Background is a solid, vibrant, saturated azure sky-blue. Takehiko Inoue Vagabond cover illustration style. 1024x1024."
    )
    
    # Variation 3: Deep Gaze & Rich Gouache Painterly Shadows
    prompt_v3 = (
        "An iconic colored close-up manga portrait of a samurai ronin. "
        "The composition shows his face looking directly at the camera, holding a green leaf stem. "
        "Warm, rich watercolor washes define his detailed face, skin texture, and wet dark hair. "
        "Stark, crisp black calligraphic outlines on his facial features and beard. "
        "Deep brown and blue-gray shadows, with high-glare sun highlights. "
        "Beautifully saturated, solid clear sky-blue background. "
        "Absolutely clean, zero muddy textures, zero blur, masterpiece quality, Takehiko Inoue's Vagabond art style. 1024x1024."
    )
    
    print("--- Generating Vagabond Color Variation 1 ---", flush=True)
    success1 = generate_image(prompt=prompt_v1, filename="vagabond_color_v1")
    
    print("\n--- Generating Vagabond Color Variation 2 ---", flush=True)
    success2 = generate_image(prompt=prompt_v2, filename="vagabond_color_v2")
    
    print("\n--- Generating Vagabond Color Variation 3 ---", flush=True)
    success3 = generate_image(prompt=prompt_v3, filename="vagabond_color_v3")
    
    sys.exit(0 if (success1 and success2 and success3) else 1)

if __name__ == "__main__":
    main()
