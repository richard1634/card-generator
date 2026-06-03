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
    print("Starting Masterpiece-Level Irelia in Vagabond Style generations via API...", flush=True)
    
    # We will generate 3 highly refined, ultra-sharp variations with maximum details
    
    # Variation 1: Breathtaking high-fidelity composition matching the iconic Musashi pose
    prompt_v1 = (
        "An absolute masterpiece, hyper-realistic colored close-up portrait painting of the champion Irelia "
        "(from League of Legends) as a wandering blade-dancer. She has warm, sun-kissed, detailed skin with realistic highlights, "
        "and deep, expressive dark eyes filled with a peaceful focus. Her delicate, highly detailed hand is holding a thin green "
        "wildflower stem with a single jagged leaf and a small, vibrant yellow dandelion blossom in front of her face. "
        "Long, wind-swept dark hair framing her face, where every lock and strand is drawn with crisp, clean calligraphic ink outlines. "
        "In Takehiko Inoue's signature Vagabond watercolor book cover art style. Masterful watercolor and gouache washes "
        "blending warm terracotta and ochre skin tones with deep, rich purple and indigo hair shadows, capturing perfect "
        "three-dimensional facial structure. Strong lighting with bright highlights on her nose, hand, and hair ornament accents. "
        "Solid, saturated, vibrantly clean sky-blue background. Absolutely crisp details, zero muddy textures, zero blur. "
        "High-fidelity masterpiece painting. 1024x1024."
    )
    
    # Variation 2: Dynamic hair locks, silver hair accessories, and elegant focus
    prompt_v2 = (
        "A supreme masterpiece, highly detailed colored manga cover painting of the champion Irelia in Takehiko Inoue's "
        "Vagabond watercolor art style. Close-up portrait, she is holding a delicate green wildflower stem with a small yellow dandelion "
        "near her face. Her expression is one of serene, absolute concentration. Extremely crisp, hand-drawn calligraphic ink outlines "
        "using fude brush pens, where every line has highly defined, coarse brush hair textures with sharp, clean boundaries. "
        "Beautifully layered watercolor washes, blending terracotta skin tones with rich purple and blue-gray shadows. "
        "Detailed silver hair ornament accents. Saturated, solid sky-blue background. Absolutely clean, zero muddy textures, "
        "zero blur, high fidelity masterpiece illustration. 1024x1024."
    )
    
    # Variation 3: Deep Gaze & Rich Gouache Shading
    prompt_v3 = (
        "An iconic colored close-up manga portrait painting of the champion Irelia in Vagabond cover art style. "
        "The composition shows her looking directly at the camera, holding a green leaf stem near her face. "
        "Warm, rich watercolor washes define her detailed face, skin texture, and wet dark hair. "
        "Stark, crisp black calligraphic outlines on her expressive dark eyes, lips, and hair locks. "
        "Deep, rich watercolor shadows blending terracotta skin washes with dark indigo accents. High-glare sun highlights. "
        "Beautifully saturated, solid clear sky-blue background. Masterpiece quality, absolutely clean, zero muddy textures, "
        "zero blur, high fidelity illustration. 1024x1024."
    )
    
    print("--- Generating Irelia Vagabond Pro Variation 1 ---", flush=True)
    success1 = generate_image(prompt=prompt_v1, filename="irelia_vagabond_pro_v1")
    
    print("\n--- Generating Irelia Vagabond Pro Variation 2 ---", flush=True)
    success2 = generate_image(prompt=prompt_v2, filename="irelia_vagabond_pro_v2")
    
    print("\n--- Generating Irelia Vagabond Pro Variation 3 ---", flush=True)
    success3 = generate_image(prompt=prompt_v3, filename="irelia_vagabond_pro_v3")
    
    sys.exit(0 if (success1 and success2 and success3) else 1)

if __name__ == "__main__":
    main()
