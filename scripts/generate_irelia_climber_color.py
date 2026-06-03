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
    print("Starting Colored Masterpiece Irelia Climber Style generations via API...", flush=True)
    
    # We will generate 3 highly refined, ultra-sharp variations that combine all user requests:
    # 1. Image is rendered in full vibrant color (Sakamoto's signature colored cover style).
    # 2. Absolutely no music notes or music sheets.
    # 3. The flower stem is held off-center (moved away from the middle of the frame, to the side near her cheek),
    #    keeping her face fully visible and clear.
    
    # Variation 1: Direct color portrait, flower held to the left, clean sky blue background with glass shards
    prompt_v1 = (
        "A masterpiece, hyper-realistic colored close-up portrait painting of the champion Irelia (League of Legends) "
        "as a wandering blade-dancer. Full vibrant color. The composition is a direct close-up face shot looking straight "
        "at the camera. She wears her traditional, elegant high-collar Ionian silk robes (no winter gear, no climbing clothes, "
        "no mountains, no snow, and no ice). Her face is perfectly clean. "
        "OFF-CENTER FLOWER GEOMETRY: Her elegant, detailed hand is raised near her temple, holding the top of a thin green plant stem "
        "off-center, to the side of her face. The stem hangs vertically down along the left side of her face (near her cheek/ear), "
        "keeping her nose, mouth, and the center of her face completely clear and fully visible. At the very bottom of the hanging stem, "
        "a single small bright yellow dandelion flower hangs upside-down near her jawline. The hand and stem cast a soft, realistic "
        "watercolor shadow on her cheek. "
        "THE CLINBER ART STYLE: In Shin-ichi Sakamoto's signature The Climber (Kokou no Hito) colored cover art style. "
        "Hypersharp technical pen outlines (0.05mm fineliner aesthetic) defining her features, hand, and dark hair locks. "
        "Highly saturated, warm terracotta and ochre skin washes blended with clean digital airbrush shading. "
        "Framed by floating shattered geometric shards of pristine, dark-reflective glass. Absolutely no music sheets or music notes. "
        "Solid, saturated, clean deep-blue background. High fidelity 1024x1024."
    )
    
    # Variation 2: Strong ochre skin tones, flower to the right, circular floating blades
    prompt_v2 = (
        "A supreme masterpiece colored manga cover portrait of the champion Irelia looking directly at the camera. "
        "Full rich color. She is wearing her classic Ionian attire with intricate silk detailing. Absolutely no winter clothes, "
        "no climbing gear, no mountains, no snow, and no ice. Her face is completely clean, showing an expression of serene, "
        "absolute concentration. OFF-CENTER FLOWER: Her hand is raised near her right temple, holding the top of a thin green stem "
        "letting it hang upside-down along the right side of her face near her cheek, leaving her full face clearly visible in the center. "
        "At the bottom of the stem, a single yellow flower hangs pointing downwards near her jaw. Her signature sharp floating "
        "silver blades frame her head in a circular fan pattern. Framed by floating shattered geometric shards of reflective glass. "
        "Absolutely no music notes or music sheets. Drawn in the hyper-precise, digital-hybrid colored style of Shin-ichi Sakamoto's "
        "The Climber. Stark chiaroscuro, warm ochre skin tones, and rich purple hair highlights against a solid clean sky-blue background. 1024x1024."
    )
    
    # Variation 3: Deep gaze, flower held to the side, rich gouache-like digital shading
    prompt_v3 = (
        "An iconic, hyper-detailed colored close-up manga facial panel of Irelia in her classic, elegant character design. "
        "Full vibrant color, face looking straight at the viewer, head and neck completely upright. Her hand is raised to the side "
        "of her head, holding the top of a thin green plant stem, letting the stem hang vertically down along the side of her face near her ear, "
        "leaving her nose and lips fully uncovered in the center of the frame. The dandelion flower at the bottom of the stem hangs "
        "upside-down near her jaw. No mountaineering elements, no climbing gear, no snow, no ice, and absolutely no music notes. "
        "Drawn in Shin-ichi Sakamoto's highly technical Climber colored cover art style: micro-detailed fineliner cross-hatching, stippling, "
        "and clean digital airbrush shading. Razor-sharp technical pen outlines on her facial features, lips, and deep, wide, glassy dark eyes. "
        "Vibrant, solid sky-blue background. Masterpiece quality, absolutely clean. 1024x1024."
    )
    
    print("--- Generating Colored Irelia Climber Variation 1 ---", flush=True)
    success1 = generate_image(prompt=prompt_v1, filename="irelia_climber_color_v1")
    
    print("\n--- Generating Colored Irelia Climber Variation 2 ---", flush=True)
    success2 = generate_image(prompt=prompt_v2, filename="irelia_climber_color_v2")
    
    print("\n--- Generating Colored Irelia Climber Variation 3 ---", flush=True)
    success3 = generate_image(prompt=prompt_v3, filename="irelia_climber_color_v3")
    
    sys.exit(0 if (success1 and success2 and success3) else 1)

if __name__ == "__main__":
    main()
