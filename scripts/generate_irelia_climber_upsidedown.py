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
    print("Starting Inverted Vertigo Irelia Climber generations via API...", flush=True)
    
    # We will generate 3 highly refined variations that translate the flower-holding pose from Musashi
    # into a dynamic, upside-down, high-contrast, chiaroscuro vertigo perspective in Shin-ichi Sakamoto's Climber style.
    
    # Variation 1: 180-degree upside-down camera tilt, holding yellow flower stem, clean background
    prompt_v1 = (
        "An absolute masterpiece, hyper-realistic colored-like close-up manga facial panel of Irelia (League of Legends) "
        "as a wandering blade-dancer. Dressed in her traditional, elegant high-collar Ionian silk robes (no winter gear, no climbing clothes). "
        "DYNAMIC INVERTED CAMERA PERSPECTIVE: The entire panel is captured from an extreme, tilted, 180-degree upside-down camera angle, "
        "creating a dreamlike vertigo and weightlessness effect. Her beautiful close-up face and long flowing dark hair locks are viewed upside-down. "
        "FLOWER-HOLDING GEOMETRY: Her detailed hand is holding the top of a thin green plant stem. The stem runs dynamically and diagonally "
        "across her face from the upside-down angle, directly in front of her nose. A single jagged green leaf grows from the stem, and a small, "
        "vibrant yellow dandelion flower is at the bottom of the stem, drawn in hypersharp technical fineliner ink lines. "
        "ALLEGORICAL SHUTTER SHARDS: She is surrounded by floating, shattered geometric shards of dark glass and drifting ink-painted "
        "classical musical notation sheets, framing her inverted face. Precise 0.05mm technical pen linework, micro-crosshatching, "
        "stippling, and dense digital zip-a-tone screentones for shadows. Stark chiaroscuro lighting, with high-glare highlights and deep, "
        "pitch-black shadows. Absolutely clean, zero muddy textures, zero blur, high-fidelity black-and-white. 1024x1024."
    )
    
    # Variation 2: Inverted Dutch-angle tilt (tilted 90 degrees), strong chiaroscuro and flower-holding
    prompt_v2 = (
        "A supreme masterpiece colored manga cover portrait of Irelia in Takehiko Inoue's and Shin-ichi Sakamoto's crossover style. "
        "DYNAMIC DUTCH ANGLE: The close-up facial shot is captured from a dramatic 90-degree tilted upside-down camera perspective, "
        "giving an intense psychological vertigo effect. Her detailed hand is raised, holding a delicate green wildflower stem with a yellow blossom. "
        "The green stem cuts diagonally down across her face in front of her dark eyes and lips. Long, dark hair strands frame her face with "
        "crisp, clean technical calligraphic ink outlines. Beautifully detailed facial structure, stippling skin textures, and dense digital "
        "screentones for shadows. No snow, no ice, no winter clothes. Solid clear sky-blue background visible through floating geometric shards. 1024x1024."
    )
    
    # Variation 3: Serene inverted gaze, floating circular blades and dandelion stem
    prompt_v3 = (
        "An iconic, hyper-detailed black-and-white close-up manga facial panel of Irelia in her classic, elegant character design. "
        "INVERTED PERSPECTIVE: The face is viewed from a tilted, upside-down camera angle, with her signature sharp floating silver blades "
        "framing her face in a circular fan pattern. Her hand is raised, holding the top of a thin green dandelion stem that runs vertically-diagonal "
        "across her face. A small yellow flower is at the bottom of the stem near her chin. No mountaineering elements, no climbing gear, no snow, "
        "and no ice. Drawn in Shin-ichi Sakamoto's highly technical Climber art style: micro-detailed fineliner cross-hatching, stippling, "
        "and textured digital screentones for shadows. High contrast black-and-white. Masterpiece quality, absolutely clean. 1024x1024."
    )
    
    print("--- Generating Irelia Inverted Climber Variation 1 ---", flush=True)
    success1 = generate_image(prompt=prompt_v1, filename="irelia_climber_inverted_v1")
    
    print("\n--- Generating Irelia Inverted Climber Variation 2 ---", flush=True)
    success2 = generate_image(prompt=prompt_v2, filename="irelia_climber_inverted_v2")
    
    print("\n--- Generating Irelia Inverted Climber Variation 3 ---", flush=True)
    success3 = generate_image(prompt=prompt_v3, filename="irelia_climber_inverted_v3")
    
    sys.exit(0 if (success1 and success2 and success3) else 1)

if __name__ == "__main__":
    main()
