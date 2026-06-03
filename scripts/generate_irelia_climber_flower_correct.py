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
    print("Starting Corrected Strict-Pose Irelia Climber generations via API...", flush=True)
    
    # We will generate 3 variations where Irelia is completely upright, looking directly at the camera,
    # but holding the dandelion stem at the top near her forehead so the flower is suspended upside-down (hanging down).
    # All variations are illustrated in Sakamoto's technical fineliner and screentone style.
    
    # Variation 1: Upright portrait, holding flower upside-down (blossom hanging down), floating glass shards & music sheets
    prompt_v1 = (
        "A masterpiece, hyper-realistic manga close-up facial panel of Irelia (League of Legends) as a wandering blade-dancer. "
        "The composition is a direct, upright close-up face shot looking straight at the camera. Her face and head are perfectly upright. "
        "She is wearing her traditional, elegant high-collar Ionian silk robes (no winter gear, no climbing clothes, no mountains, no snow/ice). "
        "FLOWER-HOLDING GEOMETRY: Her elegant, detailed hand is raised in front of her forehead. Her bent fingers, thumb, and index finger "
        "are holding the top of a thin green plant stem near her forehead. The green plant stem is held upside-down, hanging vertically straight "
        "down the center of her face, directly in front of her nose and mouth. At the very bottom of the hanging stem, a single small "
        "bright yellow dandelion flower hangs upside-down, pointing downwards. Her face is clean, and the hand and hanging stem cast "
        "a soft, realistic watercolor shadow on her face. "
        "ALLEGORICAL MASTERPIECE STYLE: Drawn in Shin-ichi Sakamoto's signature Climber (Kokou no Hito) art style: hypersharp technical "
        "pen linework (0.05mm fineliner drawings), meticulous manual cross-hatching, stippling, and dense zip-a-tone digital screentones for shadows. "
        "Framed by floating shattered geometric shards of dark glass and drifting ink-painted classical musical notation sheets. "
        "Intense chiaroscuro, with high-glare highlights and deep, crushing pitch-black shadows. Absolutely clean, zero muddy textures, "
        "zero blur, high-fidelity black-and-white. 1024x1024."
    )
    
    # Variation 2: Upright portrait, flower held upside-down, circular floating blades, no music sheets (pure blade-dancer theme)
    prompt_v2 = (
        "A supreme masterpiece high-contrast manga close-up portrait panel of the champion Irelia looking directly at the camera. "
        "The face and head are completely upright. She is wearing her classic Ionian attire with intricate silk detailing. "
        "Absolutely no climbing clothes, no winter gear, no snow, no ice. Her face is clean, with an expression of serene, absolute concentration. "
        "FLOWER-HOLDING GEOMETRY: Her hand is raised near her forehead, holding the top of a thin green wildflower stem, letting it hang upside-down. "
        "The green stem runs vertically straight down the middle of her face, covering her nose and lips. At the very bottom of the stem, "
        "a single yellow flower hangs upside-down. Her signature sharp floating silver blades frame her head in a circular fan pattern. "
        "The background is filled with abstract, floating shattered geometric shards of dark glass depicting her psychological mental space. "
        "Drawn in the hyper-precise, digital-hybrid manga style of Shin-ichi Sakamoto's The Climber: razor-thin fineliner hatching, "
        "meticulous manual dot-stippling, and layered digital zip-a-tone screentones for shadows. Stark chiaroscuro. 1024x1024."
    )
    
    # Variation 3: Deep emotional gaze, holding flower upside-down, rich gouache-like screentone shading
    prompt_v3 = (
        "An iconic, hyper-detailed black-and-white close-up manga facial panel of Irelia in her classic, elegant character design. "
        "Face looking straight at the viewer, head and neck completely upright. Her hand is raised near her forehead, holding the top of "
        "a thin green plant stem, letting the stem hang vertically straight down the center of her face, covering her nose and lips. "
        "The dandelion flower at the bottom of the stem is held upside-down, hanging pointing downwards near her chin. "
        "No mountaineering elements, no climbing gear, no snow, and no ice. Her hair and face are completely clean. "
        "Drawn in Shin-ichi Sakamoto's highly technical Climber art style: micro-detailed fineliner cross-hatching, stippling, "
        "and textured digital screentones for shadows. Razor-sharp technical pen outlines on her facial features, lips, and deep, wide, "
        "glassy dark eyes. High contrast black-and-white. Masterpiece quality, absolutely clean. 1024x1024."
    )
    
    print("--- Generating Corrected Irelia Climber Variation 1 ---", flush=True)
    success1 = generate_image(prompt=prompt_v1, filename="irelia_climber_correct_v1")
    
    print("\n--- Generating Corrected Irelia Climber Variation 2 ---", flush=True)
    success2 = generate_image(prompt=prompt_v2, filename="irelia_climber_correct_v2")
    
    print("\n--- Generating Corrected Irelia Climber Variation 3 ---", flush=True)
    success3 = generate_image(prompt=prompt_v3, filename="irelia_climber_correct_v3")
    
    sys.exit(0 if (success1 and success2 and success3) else 1)

if __name__ == "__main__":
    main()
