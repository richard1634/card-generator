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
    print("Starting Irelia Climber Style Close-Up Facial Panel generations via API...", flush=True)
    
    # Variation 1: Pure close-up panel looking directly at the camera, silver blade ornaments, no climbing gear
    prompt_v1 = (
        "A masterpiece, hyper-realistic manga close-up facial panel of the champion Irelia (League of Legends) "
        "as a wandering blade-dancer. The composition is a direct close-up face shot looking straight at the camera, "
        "with an intense, serene, glassy-eyed expression of deep mental focus. No climbing gear, no snow, and no climbing elements. "
        "Drawn in Shin-ichi Sakamoto's signature Climber (Kokou no Hito) manga style: hypersharp technical pen linework "
        "resembling 0.05mm fineliner ink drawings, meticulous manual cross-hatching, stippling, and dense zip-a-tone screentones. "
        "Intricate dark flowing hair locks and detailed silver blade ornaments framing her head are rendered in crisp, "
        "razor-thin ink lines. Intense chiaroscuro lighting, with high-glare highlights and deep, pitch-black shadows. "
        "Absolutely clean, zero muddy textures, zero blur, high-fidelity black-and-white print. 1024x1024."
    )
    
    # Variation 2: Strong chiaroscuro lighting on her face and eyes, highly detailed hair strands
    prompt_v2 = (
        "A supreme masterpiece high-contrast manga close-up portrait panel of the champion Irelia looking directly at the camera. "
        "Her expression is calm, silent, and highly detailed. No climbing elements, no frost, and no mountaineering gear. "
        "Drawn in the hyper-precise digital-hybrid manga style of Shin-ichi Sakamoto's The Climber: razor-thin fineliner hatching, "
        "meticulous dot-stippling, and layered digital screentone shading for soft skin shadows. "
        "Her long, dark dark hair strands and elegant silver headpiece are drawn with hypersharp ink outlines. "
        "Dramatic chiaroscuro with pitch-black shadows covering one side of her face, and high-glare white highlights on the other. "
        "Perfect three-dimensional anatomical facial structure. High fidelity black-and-white. 1024x1024."
    )
    
    # Variation 3: Serene gaze with floating silver blades framing her face in sharp fineliner detail
    prompt_v3 = (
        "An iconic colored-like black-and-white close-up manga facial panel of Irelia (from League of Legends). "
        "The composition shows her face looking straight at the viewer, with her signature sharp floating silver blades "
        "framing her face in a circular fan pattern. No winter gear, no snow, no mountain elements. "
        "Drawn in Shin-ichi Sakamoto's highly technical Climber art style: micro-detailed cross-hatching, stippling, "
        "and textured digital screentones for shadows. Razor-sharp technical pen outlines on her facial features, "
        "lips, and deep dark eyes. Crisp high contrast black-and-white. Masterpiece quality, absolutely clean. 1024x1024."
    )
    
    print("--- Generating Irelia Climber Face Variation 1 ---", flush=True)
    success1 = generate_image(prompt=prompt_v1, filename="irelia_climber_face_v1")
    
    print("\n--- Generating Irelia Climber Face Variation 2 ---", flush=True)
    success2 = generate_image(prompt=prompt_v2, filename="irelia_climber_face_v2")
    
    print("\n--- Generating Irelia Climber Face Variation 3 ---", flush=True)
    success3 = generate_image(prompt=prompt_v3, filename="irelia_climber_face_v3")
    
    sys.exit(0 if (success1 and success2 and success3) else 1)

if __name__ == "__main__":
    main()
