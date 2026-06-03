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
    print("Starting Masterpiece-Level Vagabond Style close-up generations via API...", flush=True)
    
    # We will generate 3 distinct variations of the Vagabond face panel, each using highly refined prompts
    # to ensure we capture the absolute best results.
    
    # Variation 1: Extreme Battle-Fatigue & Sharp Ink Details
    prompt_v1 = (
        "A masterpiece, hyper-detailed manga close-up facial panel of a legendary samurai ronin. "
        "Drawn in Takehiko Inoue's signature Vagabond style. The face is captured in an intense, wide-eyed expression "
        "of absolute concentration and fatigue, sweat running down his skin. Extreme, razor-sharp detail: "
        "every single strand of windblown dark hair is drawn in crisp black ink; individual crisp sweat droplets; "
        "realistic detailed skin pores and scars. Bold, highly defined calligraphic fude brush strokes with sharp, "
        "clean edges. Layered, clean, high-contrast sumi-e ink dilutions showing crisp shading and three-dimensional depth. "
        "Perfectly clean, textured organic fibrous white Washi paper background. Absolutely zero blur, zero muddy textures, "
        "zero smears. Pure, high-contrast, sharp black India ink on clean white paper. Masterpiece illustration. 1024x1024."
    )
    
    # Variation 2: Calm, Zen-like Focus & Intricate Linework
    prompt_v2 = (
        "A breathtaking, high-fidelity manga close-up portrait panel of a samurai ronin in calm, intense focus. "
        "Highly realistic, detailed facial structure, sharp dark eyes with detailed reflection. Drawn in Takehiko Inoue's "
        "Vagabond manga style. Masterful calligraphic linework using fude brush pens, where every line has highly defined, "
        "crisp, coarse brush hair textures but with perfect sharp edges. Crisp, clean ink washes creating deep "
        "three-dimensional anatomical shadows. No mud, no blur, high contrast black-and-white. Clean textured paper background. 1024x1024."
    )
    
    # Variation 3: Dynamic Action-Panel with Bold Splatter Shading
    prompt_v3 = (
        "An iconic, hyper-detailed action manga close-up facial panel of a samurai ronin. Intense expression, "
        "sharp crisp linework, wind-swept hair strands. High-contrast bold black ink lines with sharp, clean boundaries. "
        "Detailed sweat beads and rugged skin textures. Sharp, distinct sumi-e ink wash gradients showing muscle definition "
        "in the face and neck. Hand-drawn brush textures. Absolutely crisp, zero blur, zero smear, masterpiece quality, "
        "Takehiko Inoue Vagabond cover art style. High fidelity black-and-white. 1024x1024."
    )
    
    print("--- Generating Vagabond Pro Variation 1 ---", flush=True)
    success1 = generate_image(prompt=prompt_v1, filename="vagabond_pro_v1")
    
    print("\n--- Generating Vagabond Pro Variation 2 ---", flush=True)
    success2 = generate_image(prompt=prompt_v2, filename="vagabond_pro_v2")
    
    print("\n--- Generating Vagabond Pro Variation 3 ---", flush=True)
    success3 = generate_image(prompt=prompt_v3, filename="vagabond_pro_v3")
    
    sys.exit(0 if (success1 and success2 and success3) else 1)

if __name__ == "__main__":
    main()
