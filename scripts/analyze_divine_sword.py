import sys
import os
from pathlib import Path
from PIL import Image
from google import genai

WORKSPACE_DIR = Path(r"C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a")
API_KEY_PATH = WORKSPACE_DIR / "api_key.txt"
MODEL_NAME = "gemini-3-pro-image-preview"

# Path to the user's downloaded splash art reference
SPLASH_ART_PATH = Path(r"C:\Users\leric\Downloads\Skin_Loading_Screen_Divine_Sword_Irelia.webp")

def main():
    print("Analyzing the official Divine Sword Irelia splash art...", flush=True)
    
    if not API_KEY_PATH.exists():
        print(f"ERROR: API key file not found at: {API_KEY_PATH}", file=sys.stderr)
        sys.exit(1)
        
    if not SPLASH_ART_PATH.exists():
        print(f"ERROR: Splash art reference not found at: {SPLASH_ART_PATH}", file=sys.stderr)
        sys.exit(1)
        
    # Read API Key
    api_key = API_KEY_PATH.read_text(encoding="utf-8").strip()
    
    # Load Splash Art
    splash_image = Image.open(SPLASH_ART_PATH)
    
    # Initialize Client
    client = genai.Client(api_key=api_key)
    
    analysis_prompt = (
        "Analyze the provided character image 'Skin_Loading_Screen_Divine_Sword_Irelia.webp'. "
        "Focus exclusively on her outfit, clothing, headpiece, collar, sleeves, and colors. "
        "Describe her outfit in extreme, meticulous, hyper-detailed visual terms. "
        "What is the exact shape of the neckline and bodice? Is it a halter neck, a sleeveless qipao, "
        "or does it have a keyhole chest cutout? "
        "What color is the fabric, and how is it layered? "
        "What do the gold collar, choker, shoulder pauldrons, hair accessories, and sashes look like? "
        "Describe it so clearly that a text-to-image AI generator can replicate it perfectly."
    )
    
    try:
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=[splash_image, analysis_prompt],
        )
        print("\n--- Divine Sword Outfit Description from Gemini ---")
        print(response.text)
        print("---------------------------------------------------\n")
        
    except Exception as e:
        print(f"ERROR during analysis: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
