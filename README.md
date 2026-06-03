# Gemini Nano Banana Pro Batch Image Generator

> [!IMPORTANT]
> **AI AGENTS:** Before doing anything, please read the [AGENT_INSTRUCTIONS.md](file:///C:/Users/leric/Documents/Codex/2026-05-19/i-need-you-to-write-a/AGENT_INSTRUCTIONS.md) file located in this directory. It contains critical information about the workspace structure, bug workarounds, and image generation protocols.

This folder contains a small Python CLI for batch image generation with Google's Gemini API. Nano Banana Pro is the public nickname for the Gemini model ID `gemini-3-pro-image-preview`.

## 1. Add your API key

Open `api_key.txt` and replace the placeholder text with your Gemini API key:

```text
AIza...
```

Keep `api_key.txt` private. Do not commit it or share it.

## 2. Add prompts

Use one of these prompt files:

- `prompts.csv`: best default, with `filename,prompt`
- `prompts.txt`: one prompt per line
- `prompts.jsonl`: one JSON object per line, useful for per-image settings

CSV example:

```csv
filename,prompt
perfume-ad,"A cinematic product photo of a glass perfume bottle on wet black stone, soft studio highlights, no text"
```

JSONL example:

```jsonl
{"filename":"wide-poster","prompt":"A futuristic city at sunrise","aspect_ratio":"16:9","image_size":"4K"}
```

## 3. Set the global system prompt

`system_prompt.txt` is applied to every request. It is currently set up to force portrait compositions intended for a final `5:7` crop.

Nano Banana Pro does not currently support `5:7` as a native API aspect-ratio value. The script uses the closest supported vertical canvas, `3:4`, and the system prompt tells the model to keep the composition safe for a `5:7` crop.

## 4. Run it

From this folder:

```powershell
python .\batch_gemini_images.py --prompts .\prompts.csv
```

Generated images are saved in `outputs`.

Common options:

```powershell
python .\batch_gemini_images.py --prompts .\prompts.jsonl --workers 1 --aspect-ratio 3:4 --image-size 2K
python .\batch_gemini_images.py --model gemini-3.1-flash-image-preview --prompts .\prompts.txt
python .\batch_gemini_images.py --overwrite
```

## 5. Use real Google Batch API pricing

The default mode sends regular API calls immediately. To get Google's discounted async Batch API pricing, install the SDK once:

```powershell
python -m pip install -r .\requirements.txt
```

Submit a cheaper async batch job:

```powershell
python .\batch_gemini_images.py --google-batch --prompts .\irelia_large_frame_handleless_blades_10.jsonl
```

That prints a job name like `batches/123456`. The job can take up to 24 hours, though many finish sooner.

Check and download the results later:

```powershell
python .\batch_gemini_images.py --google-batch --batch-job batches/123456 --poll
```

Or submit and wait in one command:

```powershell
python .\batch_gemini_images.py --google-batch --prompts .\irelia_large_frame_handleless_blades_10.jsonl --poll
```

## Notes

- Default model: `gemini-3-pro-image-preview` for Nano Banana Pro.
- Default aspect ratio: `3:4`, with the system prompt composing for final `5:7`.
- If you hit rate limits, lower `--workers` to `1` and add `--delay 2`.
- For Gemini 3 image models, supported image sizes include `1K`, `2K`, and `4K`.
- Google Batch API mode is asynchronous and costs 50% of standard interactive API pricing.
- The script writes a JSONL run log to `outputs/batch_results.jsonl`.
