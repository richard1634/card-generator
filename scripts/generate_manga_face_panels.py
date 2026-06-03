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
    print("Starting Manga Close-Up Facial Panel Generations via Google GenAI API...", flush=True)
    
    # Prompt 1: Vagabond Close-up Face Shot
    vagabond_face_prompt = (
        "An iconic, hyper-detailed manga close-up face panel of a samurai ronin. "
        "The character has an intense, wild-eyed expression of extreme exhaustion, sweat dripping down his face, "
        "dirt and minor battle scars rendered in raw ink. Drawn with coarse, textured fude brush strokes and thick "
        "calligraphic lines. Deep, high-contrast black India ink shadows, with layered grey ink wash (sumi-e) "
        "shading that shows skin wrinkles and stubble details. Hand-painted ink splatters on fibrous organic Washi "
        "paper texture. Takehiko Inoue's Vagabond manga close-up panel style. High fidelity black-and-white. 1024x1024."
    )
    
    # Prompt 2: The Climber Close-up Face Shot
    climber_face_prompt = (
        "A breathtaking, hyper-realistic manga close-up face panel of a solitary mountain climber. "
        "His eyes are wide, glassy, reflecting the vast sheer ice mountain peaks. Tiny details like delicate frost "
        "and ice crystals clinging to his eyelashes and thick eyebrows. Extreme cold windburn and raw exhaustion on "
        "his skin, rendered in hypersharp, razor-thin technical pen fineliner strokes. Meticulous, manual cross-hatching "
        "and dense zip-a-tone / digital screentone shading. High-glare snow light contrasting with deep, pitch-black "
        "shadows. Shin-ichi Sakamoto's The Climber (Kokou no Hito) close-up panel style. High fidelity black-and-white. 1024x1024."
    )
    
    print("--- Generating Vagabond Close-Up Panel ---", flush=True)
    success1 = generate_image(prompt=vagabond_face_prompt, filename="vagabond_face_panel")
    
    print("\n--- Generating Climber Close-Up Panel ---", flush=True)
    success2 = generate_image(prompt=climber_face_prompt, filename="climber_face_panel")
    
    sys.exit(0 if (success1 and success2) else 1)

if __name__ == "__main__":
    main()
