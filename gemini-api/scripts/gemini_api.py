#!/usr/bin/env python3
"""
Gemini API Script

Multimodal API client for Gemini 3 series models via REST API.
Prioritizes Pro models for all tasks.

Usage:
    python gemini_api.py text "prompt" [--model flash|pro] [--thinking LEVEL]
    python gemini_api.py vision image.jpg "prompt" [--model flash|pro]
    python gemini_api.py generate "prompt" -o output.png [--model flash|pro-image]
    python gemini_api.py edit input.jpg "instructions" -o output.png [--model flash|pro-image]

Defaults:
    - text: gemini-3.1-pro-preview
    - vision: gemini-3.1-pro-preview
    - generate/edit: gemini-3-pro-image-preview (Nano Banana Pro)

Requires GEMINI_API_KEY environment variable.
"""

import argparse
import base64
import json
import os
import sys
import urllib.request
import urllib.error
from pathlib import Path


# Model mappings
TEXT_MODELS = {
    "flash": "gemini-3-flash-preview",
    "pro": "gemini-3.1-pro-preview",
}

IMAGE_MODELS = {
    "flash": "gemini-2.5-flash-image",
    "pro-image": "gemini-3-pro-image-preview",
}

API_BASE = "https://generativelanguage.googleapis.com/v1beta/models"


def get_api_key():
    """Get API key from environment."""
    key = os.environ.get("GEMINI_API_KEY")
    if not key:
        print("Error: GEMINI_API_KEY environment variable not set", file=sys.stderr)
        sys.exit(1)
    return key


def call_gemini_api(model_id: str, contents: list, response_modalities: list = None, thinking_level: str = None) -> dict:
    """Call Gemini API and return response."""
    api_key = get_api_key()
    url = f"{API_BASE}/{model_id}:generateContent?key={api_key}"

    payload = {"contents": contents}

    # Build generation config
    gen_config = {}
    if response_modalities:
        gen_config["responseModalities"] = response_modalities
    if thinking_level:
        gen_config["thinkingConfig"] = {"thinkingLevel": thinking_level}

    if gen_config:
        payload["generationConfig"] = gen_config

    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST"
    )

    try:
        with urllib.request.urlopen(req, timeout=180) as response:
            return json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        error_body = e.read().decode("utf-8")
        print(f"API Error {e.code}: {error_body}", file=sys.stderr)
        sys.exit(1)
    except urllib.error.URLError as e:
        print(f"Network Error: {e.reason}", file=sys.stderr)
        sys.exit(1)


def extract_text_from_response(response: dict) -> str:
    """Extract text from API response."""
    try:
        parts = response["candidates"][0]["content"]["parts"]
        texts = [part["text"] for part in parts if "text" in part]
        return "\n".join(texts)
    except (KeyError, IndexError) as e:
        print(f"Error parsing response: {e}", file=sys.stderr)
        print(f"Response: {json.dumps(response, indent=2)}", file=sys.stderr)
        sys.exit(1)


def extract_image_from_response(response: dict) -> tuple[bytes, str]:
    """Extract image data and mime type from API response."""
    try:
        parts = response["candidates"][0]["content"]["parts"]
        for part in parts:
            if "inlineData" in part:
                data = part["inlineData"]["data"]
                mime_type = part["inlineData"].get("mimeType", "image/png")
                return base64.b64decode(data), mime_type

        # Check for text response
        for part in parts:
            if "text" in part:
                print(f"Model response: {part['text']}", file=sys.stderr)

        print("Error: No image found in response", file=sys.stderr)
        sys.exit(1)
    except (KeyError, IndexError) as e:
        print(f"Error parsing response: {e}", file=sys.stderr)
        print(f"Response: {json.dumps(response, indent=2)}", file=sys.stderr)
        sys.exit(1)


def encode_image(image_path: str) -> tuple[str, str]:
    """Read and base64 encode an image file."""
    path = Path(image_path)
    if not path.exists():
        print(f"Error: Image file not found: {image_path}", file=sys.stderr)
        sys.exit(1)

    ext = path.suffix.lower()
    mime_types = {
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".png": "image/png",
        ".gif": "image/gif",
        ".webp": "image/webp",
    }
    mime_type = mime_types.get(ext, "image/png")

    with open(path, "rb") as f:
        data = base64.b64encode(f.read()).decode("utf-8")

    return data, mime_type


def cmd_text(args):
    """Text generation command."""
    model_id = TEXT_MODELS.get(args.model, TEXT_MODELS["pro"])
    contents = [{"parts": [{"text": args.prompt}]}]

    print(f"Calling {model_id}...", file=sys.stderr)
    response = call_gemini_api(model_id, contents, thinking_level=args.thinking)
    print(extract_text_from_response(response))


def cmd_vision(args):
    """Vision/image understanding command."""
    model_id = TEXT_MODELS.get(args.model, TEXT_MODELS["pro"])
    image_data, mime_type = encode_image(args.image)

    contents = [{
        "parts": [
            {"inlineData": {"mimeType": mime_type, "data": image_data}},
            {"text": args.prompt}
        ]
    }]

    print(f"Analyzing image with {model_id}...", file=sys.stderr)
    # Vision outputs text only
    response = call_gemini_api(model_id, contents, thinking_level=args.thinking)
    print(extract_text_from_response(response))


def cmd_generate(args):
    """Image generation command."""
    model_id = IMAGE_MODELS.get(args.model, IMAGE_MODELS["pro-image"])
    contents = [{"parts": [{"text": args.prompt}]}]

    print(f"Generating image with {model_id}...", file=sys.stderr)
    response = call_gemini_api(
        model_id, contents,
        response_modalities=["TEXT", "IMAGE"]
    )

    image_data, _ = extract_image_from_response(response)
    output = Path(args.output)
    with open(output, "wb") as f:
        f.write(image_data)

    print(f"Image saved to: {output}")


def cmd_edit(args):
    """Image editing command."""
    model_id = IMAGE_MODELS.get(args.model, IMAGE_MODELS["pro-image"])
    image_data, mime_type = encode_image(args.input)

    contents = [{
        "parts": [
            {"inlineData": {"mimeType": mime_type, "data": image_data}},
            {"text": args.prompt}
        ]
    }]

    print(f"Editing image with {model_id}...", file=sys.stderr)
    response = call_gemini_api(
        model_id, contents,
        response_modalities=["TEXT", "IMAGE"]
    )

    result_data, _ = extract_image_from_response(response)
    output = Path(args.output)
    with open(output, "wb") as f:
        f.write(result_data)

    print(f"Edited image saved to: {output}")


def main():
    parser = argparse.ArgumentParser(
        description="Gemini 3/3.1 series multimodal API client"
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    # Text generation (defaults to gemini-3.1-pro)
    text_parser = subparsers.add_parser("text", help="Text generation")
    text_parser.add_argument("prompt", help="Text prompt")
    text_parser.add_argument("--model", choices=["flash", "pro"], default="pro")
    text_parser.add_argument("--thinking", choices=["low", "medium", "high"], default="high")
    text_parser.set_defaults(func=cmd_text)

    # Vision / image understanding (defaults to gemini-3.1-pro)
    vision_parser = subparsers.add_parser("vision", help="Analyze/understand an image")
    vision_parser.add_argument("image", help="Image file path")
    vision_parser.add_argument("prompt", help="Question or instruction about the image")
    vision_parser.add_argument("--model", choices=["flash", "pro"], default="pro")
    vision_parser.add_argument("--thinking", choices=["low", "medium", "high"], default="high")
    vision_parser.set_defaults(func=cmd_vision)

    # Image generation (defaults to Nano Banana Pro)
    gen_parser = subparsers.add_parser("generate", help="Generate image from prompt")
    gen_parser.add_argument("prompt", help="Image generation prompt")
    gen_parser.add_argument("-o", "--output", required=True, help="Output file path")
    gen_parser.add_argument("--model", choices=["flash", "pro-image"], default="pro-image")
    gen_parser.set_defaults(func=cmd_generate)

    # Image editing (defaults to Nano Banana Pro)
    edit_parser = subparsers.add_parser("edit", help="Edit an existing image")
    edit_parser.add_argument("input", help="Input image file path")
    edit_parser.add_argument("prompt", help="Edit instructions")
    edit_parser.add_argument("-o", "--output", required=True, help="Output file path")
    edit_parser.add_argument("--model", choices=["flash", "pro-image"], default="pro-image")
    edit_parser.set_defaults(func=cmd_edit)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
