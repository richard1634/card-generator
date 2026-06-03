#!/usr/bin/env python3
"""Batch image generation for Gemini / Nano Banana Pro.

Uses Google's Gemini REST API directly so the script works with a standard
Python install and does not require the Google SDK.
"""

from __future__ import annotations

import argparse
import base64
import csv
import json
import mimetypes
import re
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Any


DEFAULT_MODEL = "gemini-3-pro-image-preview"
API_URL = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
IMAGE_EXTENSIONS = {
    "image/png": ".png",
    "image/jpeg": ".jpg",
    "image/webp": ".webp",
}
COMPLETED_BATCH_STATES = {
    "JOB_STATE_SUCCEEDED",
    "JOB_STATE_FAILED",
    "JOB_STATE_CANCELLED",
    "JOB_STATE_EXPIRED",
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Batch-generate images with Gemini Nano Banana Pro."
    )
    parser.add_argument(
        "--prompts",
        default="prompts.csv",
        help="Prompt file: .txt, .csv, or .jsonl. Default: prompts.csv",
    )
    parser.add_argument(
        "--api-key-file",
        default="api_key.txt",
        help="Text file containing your Gemini API key. Default: api_key.txt",
    )
    parser.add_argument(
        "--system-prompt-file",
        default="system_prompt.txt",
        help="Optional system prompt file applied to every request. Default: system_prompt.txt",
    )
    parser.add_argument(
        "--output-dir",
        default="outputs",
        help="Folder for generated images and logs. Default: outputs",
    )
    parser.add_argument(
        "--model",
        default=DEFAULT_MODEL,
        help=f"Gemini model ID. Default: {DEFAULT_MODEL}",
    )
    parser.add_argument(
        "--aspect-ratio",
        default="3:4",
        help="Default output aspect ratio. Nano Banana Pro supports 3:4, not native 5:7. Default: 3:4",
    )
    parser.add_argument(
        "--image-size",
        default="2K",
        help="Default image size for Gemini 3 image models: 1K, 2K, or 4K. Default: 2K",
    )
    parser.add_argument(
        "--workers",
        type=int,
        default=2,
        help="Concurrent requests. Keep low to avoid rate limits. Default: 2",
    )
    parser.add_argument(
        "--retries",
        type=int,
        default=3,
        help="Retries per prompt after API/rate-limit failures. Default: 3",
    )
    parser.add_argument(
        "--delay",
        type=float,
        default=0.0,
        help="Delay in seconds before each request. Useful for rate limits. Default: 0",
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Regenerate files even if an output image already exists.",
    )
    parser.add_argument(
        "--google-batch",
        action="store_true",
        help="Use Google's real async Batch API for 50%% discounted generation.",
    )
    parser.add_argument(
        "--batch-display-name",
        default=None,
        help="Display name for Google Batch API jobs. Default: generated from prompt file and timestamp.",
    )
    parser.add_argument(
        "--poll",
        action="store_true",
        help="After creating a Google Batch API job, poll until it finishes and download results.",
    )
    parser.add_argument(
        "--poll-interval",
        type=int,
        default=30,
        help="Seconds between Google Batch API status checks. Default: 30",
    )
    parser.add_argument(
        "--batch-job",
        default=None,
        help="Existing Google Batch API job name to check/download, e.g. batches/123456.",
    )
    return parser.parse_args()


def read_api_key(path: Path) -> str:
    if not path.exists():
        raise FileNotFoundError(f"API key file not found: {path}")
    key = path.read_text(encoding="utf-8").strip()
    if not key or key == "PASTE_YOUR_GEMINI_API_KEY_HERE":
        raise ValueError(f"Put your Gemini API key in {path} first.")
    return key


def read_optional_text(path: Path) -> str | None:
    if not path.exists():
        return None
    text = path.read_text(encoding="utf-8").strip()
    return text or None


def load_prompts(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        raise FileNotFoundError(f"Prompt file not found: {path}")

    suffix = path.suffix.lower()
    if suffix == ".txt":
        rows = []
        for index, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            prompt = line.strip()
            if prompt:
                rows.append({"filename": f"image-{index:03d}", "prompt": prompt})
        return rows

    if suffix == ".csv":
        with path.open("r", encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle)
            if "prompt" not in (reader.fieldnames or []):
                raise ValueError("CSV prompt file must include a 'prompt' column.")
            rows = []
            for index, row in enumerate(reader, 1):
                prompt = (row.get("prompt") or "").strip()
                if prompt:
                    filename = (row.get("filename") or f"image-{index:03d}").strip()
                    rows.append({**row, "filename": filename, "prompt": prompt})
            return rows

    if suffix == ".jsonl":
        rows = []
        for index, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if not line.strip():
                continue
            row = json.loads(line)
            if not row.get("prompt"):
                raise ValueError(f"JSONL line {index} is missing a prompt.")
            row.setdefault("filename", f"image-{index:03d}")
            rows.append(row)
        return rows

    raise ValueError("Prompt file must be .txt, .csv, or .jsonl")


def safe_stem(value: str, fallback: str) -> str:
    stem = re.sub(r"[^A-Za-z0-9._-]+", "-", value.strip()).strip(".-_")
    return stem[:120] or fallback


def make_payload(
    row: dict[str, Any],
    default_aspect_ratio: str,
    default_image_size: str,
    system_prompt: str | None,
) -> dict[str, Any]:
    prompt = row["prompt"]
    aspect_ratio = (row.get("aspect_ratio") or default_aspect_ratio).strip()
    image_size = (row.get("image_size") or default_image_size).strip()

    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "responseModalities": ["IMAGE"],
            "imageConfig": {
                "aspectRatio": aspect_ratio,
                "imageSize": image_size,
            },
        },
    }
    seed = str(row.get("seed") or "").strip()
    if seed:
        payload["generationConfig"]["seed"] = int(seed)
    if system_prompt:
        payload["systemInstruction"] = {"parts": [{"text": system_prompt}]}
    return payload


def make_batch_request(
    row: dict[str, Any],
    default_aspect_ratio: str,
    default_image_size: str,
    system_prompt: str | None,
) -> dict[str, Any]:
    payload = make_payload(row, default_aspect_ratio, default_image_size, system_prompt)
    request: dict[str, Any] = {
        "contents": payload["contents"],
        "generation_config": payload["generationConfig"],
    }
    if system_prompt:
        request["system_instruction"] = payload["systemInstruction"]
    return request


def post_json(url: str, api_key: str, payload: dict[str, Any], timeout: int = 180) -> dict[str, Any]:
    body = json.dumps(payload).encode("utf-8")
    request = urllib.request.Request(
        url,
        data=body,
        method="POST",
        headers={
            "Content-Type": "application/json",
            "x-goog-api-key": api_key,
        },
    )
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return json.loads(response.read().decode("utf-8"))


def extract_images(response: dict[str, Any]) -> list[tuple[bytes, str]]:
    images = []
    for candidate in response.get("candidates", []):
        content = candidate.get("content", {})
        for part in content.get("parts", []):
            inline_data = part.get("inlineData") or part.get("inline_data")
            if not inline_data:
                continue
            mime_type = inline_data.get("mimeType") or inline_data.get("mime_type") or "image/png"
            data = inline_data.get("data")
            if data:
                images.append((base64.b64decode(data), mime_type))
    return images


def state_name(value: Any) -> str:
    name = getattr(value, "name", None)
    if name:
        return str(name)
    return str(value)


def import_genai() -> tuple[Any, Any]:
    try:
        from google import genai
        from google.genai import types
    except ModuleNotFoundError as error:
        raise RuntimeError(
            "Google Batch API mode requires the Google GenAI SDK. Install it with: "
            "python -m pip install google-genai"
        ) from error
    return genai, types


def write_batch_input_file(
    rows: list[dict[str, Any]],
    args: argparse.Namespace,
    system_prompt: str | None,
    work_dir: Path,
) -> tuple[Path, dict[str, str]]:
    batch_dir = work_dir / "batch_jobs"
    batch_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    batch_input_path = batch_dir / f"batch-input-{stamp}.jsonl"
    key_to_filename = {}

    with batch_input_path.open("w", encoding="utf-8") as handle:
        for index, row in enumerate(rows, 1):
            fallback = f"image-{index:03d}"
            stem = safe_stem(str(row.get("filename") or fallback), fallback)
            key = f"{index:03d}-{stem}"
            key_to_filename[key] = stem
            line = {
                "key": key,
                "request": make_batch_request(row, args.aspect_ratio, args.image_size, system_prompt),
            }
            handle.write(json.dumps(line, ensure_ascii=False) + "\n")

    mapping_path = batch_input_path.with_suffix(".mapping.json")
    mapping_path.write_text(json.dumps(key_to_filename, indent=2), encoding="utf-8")
    return batch_input_path, key_to_filename


def save_batch_images(
    result_jsonl: str,
    key_to_filename: dict[str, str],
    output_dir: Path,
) -> list[dict[str, Any]]:
    results = []
    for line_number, line in enumerate(result_jsonl.splitlines(), 1):
        if not line.strip():
            continue
        item = json.loads(line)
        key = item.get("key") or f"line-{line_number:03d}"
        stem = key_to_filename.get(key) or safe_stem(key, f"line-{line_number:03d}")

        if item.get("error"):
            results.append({"ok": False, "key": key, "filename": stem, "error": item["error"]})
            continue

        response = item.get("response") or item
        images = extract_images(response)
        if not images:
            results.append({"ok": False, "key": key, "filename": stem, "error": "No image data in batch result."})
            continue

        saved_files = []
        for image_index, (image_bytes, mime_type) in enumerate(images, 1):
            ext = IMAGE_EXTENSIONS.get(mime_type) or mimetypes.guess_extension(mime_type) or ".img"
            suffix = "" if len(images) == 1 else f"-{image_index}"
            output_path = output_dir / f"{stem}{suffix}{ext}"
            output_path.write_bytes(image_bytes)
            saved_files.append(output_path.name)

        results.append({"ok": True, "key": key, "filename": ", ".join(saved_files)})
    return results


def run_google_batch(
    args: argparse.Namespace,
    api_key: str,
    prompts: list[dict[str, Any]],
    system_prompt: str | None,
    output_dir: Path,
) -> int:
    genai, types = import_genai()
    client = genai.Client(api_key=api_key)
    batch_dir = output_dir / "batch_jobs"
    batch_dir.mkdir(parents=True, exist_ok=True)

    if args.batch_job:
        job_name = args.batch_job
        mapping_files = sorted(batch_dir.glob("batch-input-*.mapping.json"), key=lambda p: p.stat().st_mtime, reverse=True)
        key_to_filename = json.loads(mapping_files[0].read_text(encoding="utf-8")) if mapping_files else {}
        print(f"Checking existing Google Batch API job: {job_name}")
        batch_job = client.batches.get(name=job_name)
    else:
        batch_input_path, key_to_filename = write_batch_input_file(prompts, args, system_prompt, output_dir)
        display_name = args.batch_display_name or f"{Path(args.prompts).stem}-{datetime.now().strftime('%Y%m%d-%H%M%S')}"
        print(f"Prepared Google Batch API input: {batch_input_path}")
        uploaded_file = client.files.upload(
            file=str(batch_input_path),
            config=types.UploadFileConfig(display_name=display_name, mime_type="jsonl"),
        )
        print(f"Uploaded batch input file: {uploaded_file.name}")
        batch_job = client.batches.create(
            model=args.model,
            src=uploaded_file.name,
            config={"display_name": display_name},
        )
        job_name = batch_job.name
        job_info_path = batch_dir / f"{safe_stem(job_name.replace('/', '-'), 'batch-job')}.json"
        job_info_path.write_text(
            json.dumps(
                {
                    "job_name": job_name,
                    "model": args.model,
                    "input_file": uploaded_file.name,
                    "local_input": str(batch_input_path),
                    "mapping_file": str(batch_input_path.with_suffix(".mapping.json")),
                    "display_name": display_name,
                },
                indent=2,
            ),
            encoding="utf-8",
        )
        print(f"Created Google Batch API job: {job_name}")
        print(f"Saved job info: {job_info_path}")

    state = state_name(batch_job.state)
    if not args.poll and state not in COMPLETED_BATCH_STATES:
        print(f"Current state: {state}")
        print(f"Come back later with: python .\\batch_gemini_images.py --google-batch --batch-job {job_name} --poll")
        return 0

    while state not in COMPLETED_BATCH_STATES:
        print(f"Current state: {state}. Waiting {args.poll_interval}s...")
        time.sleep(max(5, args.poll_interval))
        batch_job = client.batches.get(name=job_name)
        state = state_name(batch_job.state)

    print(f"Job finished with state: {state}")
    if state != "JOB_STATE_SUCCEEDED":
        print(f"Batch job did not succeed: {getattr(batch_job, 'error', None)}", file=sys.stderr)
        return 1

    dest = getattr(batch_job, "dest", None)
    result_file_name = getattr(dest, "file_name", None) or getattr(dest, "fileName", None)
    if not result_file_name:
        print("Batch job succeeded but no result file was found.", file=sys.stderr)
        return 1

    print(f"Downloading result file: {result_file_name}")
    result_bytes = client.files.download(file=result_file_name)
    result_jsonl = result_bytes.decode("utf-8") if isinstance(result_bytes, bytes) else str(result_bytes)
    result_path = batch_dir / f"{safe_stem(job_name.replace('/', '-'), 'batch-job')}-results.jsonl"
    result_path.write_text(result_jsonl, encoding="utf-8")

    results = save_batch_images(result_jsonl, key_to_filename, output_dir)
    log_path = output_dir / "batch_results.jsonl"
    with log_path.open("a", encoding="utf-8") as handle:
        for result in results:
            handle.write(json.dumps({"google_batch_job": job_name, **result}, ensure_ascii=False) + "\n")

    for result in results:
        status = "saved" if result["ok"] else "failed"
        detail = result.get("filename") if result["ok"] else result.get("error")
        print(f"[{result.get('key')}] {status}: {detail}")

    failures = [result for result in results if not result["ok"]]
    print(f"Done. {len(results) - len(failures)} succeeded, {len(failures)} failed.")
    print(f"Images, logs, and batch metadata are in: {output_dir}")
    return 1 if failures else 0


def api_error_message(error: urllib.error.HTTPError) -> str:
    try:
        body = error.read().decode("utf-8")
        parsed = json.loads(body)
        return parsed.get("error", {}).get("message", body)
    except Exception:
        return str(error)


def generate_one(
    row: dict[str, Any],
    index: int,
    args: argparse.Namespace,
    api_key: str,
    output_dir: Path,
    system_prompt: str | None,
) -> dict[str, Any]:
    fallback = f"image-{index:03d}"
    stem = safe_stem(str(row.get("filename") or fallback), fallback)
    existing = list(output_dir.glob(f"{stem}.*"))
    if existing and not args.overwrite:
        return {"ok": True, "filename": existing[0].name, "skipped": True}

    payload = make_payload(row, args.aspect_ratio, args.image_size, system_prompt)
    url = API_URL.format(model=args.model)
    last_error = None

    for attempt in range(1, args.retries + 2):
        if args.delay:
            time.sleep(args.delay)
        try:
            response = post_json(url, api_key, payload)
            images = extract_images(response)
            if not images:
                raise RuntimeError("API response did not include image data.")

            saved_files = []
            for image_index, (image_bytes, mime_type) in enumerate(images, 1):
                ext = IMAGE_EXTENSIONS.get(mime_type) or mimetypes.guess_extension(mime_type) or ".img"
                suffix = "" if len(images) == 1 else f"-{image_index}"
                output_path = output_dir / f"{stem}{suffix}{ext}"
                output_path.write_bytes(image_bytes)
                saved_files.append(output_path.name)

            return {"ok": True, "filename": ", ".join(saved_files), "skipped": False}
        except urllib.error.HTTPError as error:
            last_error = api_error_message(error)
            if error.code not in {429, 500, 502, 503, 504}:
                break
        except Exception as error:
            last_error = str(error)

        if attempt <= args.retries:
            time.sleep(min(2 ** attempt, 30))

    return {"ok": False, "filename": stem, "error": last_error or "Unknown error"}


def main() -> int:
    args = parse_args()
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    try:
        api_key = read_api_key(Path(args.api_key_file))
        system_prompt = read_optional_text(Path(args.system_prompt_file))
        prompts = load_prompts(Path(args.prompts))
    except Exception as error:
        print(f"Setup error: {error}", file=sys.stderr)
        return 2

    if not prompts:
        print("No prompts found.", file=sys.stderr)
        return 2

    if args.google_batch or args.batch_job:
        try:
            return run_google_batch(args, api_key, prompts, system_prompt, output_dir)
        except Exception as error:
            print(f"Google Batch API error: {error}", file=sys.stderr)
            return 1

    log_path = output_dir / "batch_results.jsonl"
    print(f"Generating {len(prompts)} image request(s) with {args.model}...")

    results = []
    with ThreadPoolExecutor(max_workers=max(1, args.workers)) as executor:
        futures = {
            executor.submit(generate_one, row, index, args, api_key, output_dir, system_prompt): index
            for index, row in enumerate(prompts, 1)
        }
        for future in as_completed(futures):
            index = futures[future]
            result = future.result()
            result["index"] = index
            results.append(result)
            status = "skipped" if result.get("skipped") else "saved" if result["ok"] else "failed"
            detail = result.get("filename") if result["ok"] else result.get("error")
            print(f"[{index:03d}] {status}: {detail}")

    with log_path.open("a", encoding="utf-8") as handle:
        for result in sorted(results, key=lambda item: item["index"]):
            handle.write(json.dumps(result, ensure_ascii=False) + "\n")

    failures = [result for result in results if not result["ok"]]
    print(f"Done. {len(results) - len(failures)} succeeded, {len(failures)} failed.")
    print(f"Images and log are in: {output_dir}")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
