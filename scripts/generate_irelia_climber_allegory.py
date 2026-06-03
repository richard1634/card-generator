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
    print("Starting Allegorical Masterpiece Irelia in Climber Style generations via API...", flush=True)
    
    # We will generate 3 highly refined variations that translate The Climber's absolute masterwork features
    # (the psychological intensity, dramatic allegorical surrealism, and chiaroscuro textures) to Irelia,
    # completely separating it from the climbing/winter theme. Instead, her blade-dancing mental focus
    # is depicted as floating geometric glass shards and ink musical sheets.
    
    # Variation 1: Direct portrait, traditional robes, floating geometric dark glass shards and musical sheets
    prompt_v1 = (
        "A supreme masterpiece digital-hybrid manga close-up facial panel of Irelia (League of Legends) as a blade-dancer. "
        "The composition is a direct, intense close-up face shot looking straight at the camera. Her face is perfectly clean, "
        "wearing her traditional, elegant high-collar Ionian silk robes. Absolutely no climbing gear, no winter clothes, "
        "no mountains, no snow, and no ice. To capture the signature psychological 'masterpiece' art style of The Climber, "
        "her intense, serene, glassy-eyed focus is depicted through a deep surreal allegory: she is surrounded by floating, "
        "shattered geometric shards of dark glass and drifting classical musical notation sheets rendered in ink. "
        "Drawn in Shin-ichi Sakamoto's technical Climber (Kokou no Hito) art style: hypersharp technical pen linework resembling "
        "0.05mm fineliner ink drawings, meticulous manual cross-hatching, stippling, and dense digital zip-a-tone screentones "
        "for shadows. Her long dark hair and her signature floating silver blades framing her head are detailed with razor-sharp "
        "technical ink outlines. Intense chiaroscuro lighting, with high-glare highlights and deep, crushing pitch-black shadows. "
        "Absolutely clean, zero muddy textures, zero blur, high-fidelity black-and-white print. 1024x1024."
    )
    
    # Variation 2: Heavy chiaroscuro, stippling textures, and shattered blade-dancer fragments
    prompt_v2 = (
        "A breathtaking, masterpiece high-contrast manga close-up facial portrait of the champion Irelia. "
        "She is wearing her classic Ionian attire with intricate silk detailing. Absolutely no winter clothes, no climbing gear, "
        "no mountains, no snow, and no ice. Her face is completely clean, showing an expression of serene, absolute concentration. "
        "The background is filled with detailed, floating shattered razor-sharp metallic blade fragments and abstract geometric shards "
        "depicting her psychological mental space. Drawn in the hyper-precise, digital-hybrid manga style of Shin-ichi Sakamoto's The Climber: "
        "razor-thin fineliner hatching, meticulous manual dot-stippling, and layered digital zip-a-tone screentones for shadows. "
        "Dramatic chiaroscuro with pitch-black shadows covering one side of her face, and blinding high-glare white highlights on the other. "
        "Perfect three-dimensional anatomical facial structure. High fidelity black-and-white. 1024x1024."
    )
    
    # Variation 3: Serene gaze with floating blades & detailed ink screentone allegories
    prompt_v3 = (
        "An iconic, hyper-detailed black-and-white close-up manga facial panel of Irelia in her classic, elegant character design. "
        "She is looking straight at the viewer, with her signature sharp floating silver blades framing her face in a circular fan pattern. "
        "No mountaineering elements, no climbing gear, no snow, no ice. Her hair and face are completely clean. "
        "The surrounding space features abstract, drifting ink-painted musical notation sheets and floating crystalline glass shards. "
        "Drawn in Shin-ichi Sakamoto's highly technical Climber art style: micro-detailed fineliner cross-hatching, stippling, "
        "and textured digital screentones for shadows. Razor-sharp technical pen outlines on her facial features, lips, and deep, wide, "
        "glassy dark eyes. High contrast black-and-white. Masterpiece quality, absolutely clean. 1024x1024."
    )
    
    print("--- Generating Irelia Climber Allegory Variation 1 ---", flush=True)
    success1 = generate_image(prompt=prompt_v1, filename="irelia_climber_allegory_v1")
    
    print("\n--- Generating Irelia Climber Allegory Variation 2 ---", flush=True)
    success2 = generate_image(prompt=prompt_v2, filename="irelia_climber_allegory_v2")
    
    print("\n--- Generating Irelia Climber Allegory Variation 3 ---", flush=True)
    success3 = generate_image(prompt=prompt_v3, filename="irelia_climber_allegory_v3")
    
    sys.exit(0 if (success1 and success2 and success3) else 1)

if __name__ == "__main__":
    main()
