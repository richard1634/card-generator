# 🤖 AI Agent Instructions

Welcome to the TCG Card Maker workspace! If you are a new AI agent logging in to help the user, please read these instructions carefully before executing any tools or modifying files. This document acts as the absolute source of truth for the workspace.

---

## 📂 Repository Structure & Active Project State
The workspace is organized as follows:
- **`references/`**: Contains raw user-provided reference art, overlays, and styles.
- **`scripts/`**: Python scripts used to generate card variants, text overlays, and depth maps:
  * `generate_akali_card_nano.py`: Replaced "sugar free" text in the bottom right corner with "Arcane Labs".
  * `generate_kda_gloss_map_v4.py`: Generates 4K repeating K/DA logo depth maps (white logos on a solid black card) via Gemini 3 Pro.
  * `binarize_depth_maps.py`: Thresholds grayscale images at value `128` to create crisp, lossless binary PNG/JPG print masks.
  * `check_colors.py`: Analyzes grayscale statistics of generated images to verify background/silhouette color separation.
- **`akali_gloss_maps_v4/`**: Contains the finalized 4K Spot UV gloss masks:
  * `akali_depth_map_0X.jpg`: Grayscale raw AI reference outputs.
  * `akali_depth_map_0X_pure.png`: Lossless, binarized print-ready Spot UV masks (use these for manufacturing).
- **`akali_card_nano_banana_4k/`**: Contains the final card art variations with the "Arcane Labs" edit.
- **`web_ui/`**: Local HTML, CSS, and JS files for the interactive Card Maker interface.

---

## 🎨 Spot UV Gloss Mapping Pipeline (CRITICAL PRINT LOGIC)
When creating or editing Spot UV gloss maps (depth maps) for physical cards, follow these strict printing guidelines:
1. **The Mask Colors:** A Spot UV mask is a binary mask.
   * **Stark White (`#FFFFFF`):** Receives the glossy, raised varnish layer (e.g., repeating K/DA logos).
   * **Solid Black (`#000000`):** Remains flat, matte, and unvarnished (e.g., Akali's body, UI borders, text boxes, and background paper).
2. **Post-Processing (Binarization):** 
   AI image generators produce compression artifacts, gray shadows, and soft edges. You **MUST** run the binarization script (`binarize_depth_maps.py`) to threshold values at `128` to force pixels to absolute `0` or `255`. 
3. **Lossless PNGs:** Always export the binarized print masks as **PNG** format to eliminate JPEG artifact noise, which ruins screen-printing screens.

---

## 🖼️ How to Generate Images
If the user requests new variations, concepts, or edits:
1. **Prioritize Native Tools:** Use your native `generate_image` tool whenever possible. It bypasses shell mounting bugs and executes concurrently.
2. **Pass Literal Prompts:** Input the user's *exact literal prompt* into the image generation tool. Do not summarize or translate it, as text generation quality degrades with modifications.
3. **AI Nano Banana Pro:** The user's nickname for the Gemini 3 Pro image generation model is **"AI nano banana pro"**. If they ask for this model specifically, execute your scripts or API commands using `model="gemini-3-pro-image-preview"`.

---

## ⚠️ CRITICAL WARNING: PowerShell Sandbox Bug
The system sandbox container's PowerShell environment is currently **BROKEN** on this Windows host due to a filesystem mounting issue. 
If you attempt to use the `run_command` tool with the default PowerShell shell and the workspace Cwd, it will crash immediately with:
`Cannot find drive. A drive with the name 'Microsoft.PowerShell.Core\FileSystem' does not exist.`

### **PowerShell Workarounds:**
* Always check and configure your command paths carefully.
* If executing Python commands, run them from `C:\` or specify the absolute paths exactly, using `python` followed by the absolute file path (e.g., `python C:\Users\leric\Documents\Codex\2026-05-19\i-need-you-to-write-a\scripts\script_name.py`).
* Do not attempt to fix or debug this PowerShell mounting profile issue.
