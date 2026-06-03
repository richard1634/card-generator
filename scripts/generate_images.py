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
    print("Starting Ultra-Detailed Manga Recreations via Google GenAI API...", flush=True)
    
    # Prompt 1: Ultra-Detailed Vagabond style
    vagabond_prompt = (
        "An authentic, masterfully crafted Japanese ink wash (sumi-e) brush painting of a wandering samurai ronin. "
        "Hand-drawn with coarse, heavily textured fude brush pens. Extremely dynamic and raw calligraphic linework "
        "that varies rapidly in thickness. Visible coarse ink splatters and rough, bristly brush hair texture along "
        "the edges of the bold lines. Textured grey wash mid-tones created by layered ink dilutions on textured, "
        "fibrous organic Washi paper. Heavy contrast black India ink shading. Tactile, anatomically precise rendering "
        "of a muscular ronin standing in a dense windblown bamboo forest. Rugged, realistic folds in his worn kimono. "
        "Wind-swept wild textured hair, hyper-detailed expressive eyes filled with intense, raw human focus and fatigue. "
        "Takehiko Inoue's Vagabond manga style. High fidelity black-and-white print. 1024x1024."
    )
    
    # Prompt 2: Ultra-Detailed The Climber style
    climber_prompt = (
        "A supreme digital-hybrid manga illustration capturing the absolute silent isolation of alpine mountaineering. "
        "Hypersharp, razor-thin technical pen linework resembling 0.05mm fineliner ink drawings. Meticulous, "
        "micro-detailed manual cross-hatching, stippling, and precise dot-shading. Dramatic chiaroscuro high-contrast "
        "lighting, utilizing dense sheets of textured digital zip-a-tone / screentones. High-glare white values against "
        "deep, crushing, pitch-black shadows. Hyper-detailed, freezing cold, monumental scale scenery of a lone "
        "mountaineer in modern high-altitude gear clinging to a sheer, massive, vertical ice wall. Hypersharp rendering "
        "of glacial crevasses, layered frost textures, windblown snow powder, and detailed safety ropes. A deep, "
        "psychological, surrealist atmosphere of lethal vertical scale and solitude. Shin-ichi Sakamoto's The Climber "
        "(Kokou no Hito) manga style. High fidelity black-and-white print. 1024x1024."
    )
    
    print("--- Generating Ultra-Detailed Vagabond Concept ---", flush=True)
    success1 = generate_image(prompt=vagabond_prompt, filename="vagabond_style_detailed")
    
    print("\n--- Generating Ultra-Detailed Climber Concept ---", flush=True)
    success2 = generate_image(prompt=climber_prompt, filename="climber_style_detailed")
    
    sys.exit(0 if (success1 and success2) else 1)

if __name__ == "__main__":
    main()
