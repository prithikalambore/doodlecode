"""Calls a free-tier vision model to extract a structured layout from a sketch.

Gemini's free tier (Google AI Studio, no credit card) is tried first; if it
fails or its free-tier rate limit is hit, a free vision model on OpenRouter
is used as a fallback. Both keys are read from the environment only — never
shipped to a browser, since doodlecode calls these server-side.
"""

from __future__ import annotations

import base64
import os

import requests

from .parsing import LayoutParseError, parse_layout_json
from .schema import COMPONENT_TYPES, Layout

GEMINI_MODEL = "gemini-2.5-flash"
GEMINI_URL = f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent"

# Free-tier vision model on OpenRouter. Free-model availability on OpenRouter
# changes over time — verify this id still has a ":free" variant before relying
# on it: https://openrouter.ai/models?order=pricing-low-to-high&modality=vision
OPENROUTER_FALLBACK_MODEL = "qwen/qwen2.5-vl-32b-instruct:free"
OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"

PROMPT = """You are extracting a UI layout from a hand-drawn sketch for code generation.

Look at the image and identify every distinct UI element. Return ONLY a JSON object
(no prose, no markdown fences) of the form:

{{"boxes": [{{"type": "<component type>", "label": "<visible text, or empty string>", "x": <left, 0-1>, "y": <top, 0-1>, "width": <0-1>, "height": <0-1>}}]}}

Coordinates are fractions of the image width/height (0,0 is top-left).
"type" must be one of exactly: {types}.
If a box is purely decorative with no text, use label: "".
Do not invent elements that are not visibly sketched.
""".format(types=", ".join(sorted(COMPONENT_TYPES)))


class ExtractionError(RuntimeError):
    pass


def _read_image_b64(image_path: str) -> tuple[str, str]:
    ext = image_path.rsplit(".", 1)[-1].lower()
    mime = {"png": "image/png", "jpg": "image/jpeg", "jpeg": "image/jpeg"}.get(ext)
    if mime is None:
        raise ExtractionError(f"unsupported image type: .{ext} (use png/jpg)")
    with open(image_path, "rb") as f:
        return base64.b64encode(f.read()).decode("ascii"), mime


def _call_gemini(image_b64: str, mime: str, api_key: str) -> str:
    response = requests.post(
        GEMINI_URL,
        params={"key": api_key},
        json={
            "contents": [
                {
                    "parts": [
                        {"text": PROMPT},
                        {"inline_data": {"mime_type": mime, "data": image_b64}},
                    ]
                }
            ],
            # Gemini 2.5 Flash's internal "thinking" tokens can otherwise consume
            # the whole output budget before any JSON is written, truncating the
            # response mid-value on denser sketches. This task needs no reasoning
            # trace, just the JSON, so thinking is turned off outright.
            "generationConfig": {
                "maxOutputTokens": 4096,
                "thinkingConfig": {"thinkingBudget": 0},
            },
        },
        timeout=30,
    )
    response.raise_for_status()
    data = response.json()
    return data["candidates"][0]["content"]["parts"][0]["text"]


def _call_openrouter(image_b64: str, mime: str, api_key: str) -> str:
    response = requests.post(
        OPENROUTER_URL,
        headers={"Authorization": f"Bearer {api_key}"},
        json={
            "model": OPENROUTER_FALLBACK_MODEL,
            "messages": [
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": PROMPT},
                        {"type": "image_url", "image_url": {"url": f"data:{mime};base64,{image_b64}"}},
                    ],
                }
            ],
        },
        timeout=30,
    )
    response.raise_for_status()
    data = response.json()
    return data["choices"][0]["message"]["content"]


def extract_layout(
    image_path: str,
    gemini_api_key: str | None = None,
    openrouter_api_key: str | None = None,
) -> Layout:
    gemini_api_key = gemini_api_key or os.environ.get("GEMINI_API_KEY")
    openrouter_api_key = openrouter_api_key or os.environ.get("OPENROUTER_API_KEY")
    if not gemini_api_key and not openrouter_api_key:
        raise ExtractionError(
            "no vision API key configured — set GEMINI_API_KEY (free tier, no "
            "card: https://aistudio.google.com/app/apikey) or OPENROUTER_API_KEY"
        )

    image_b64, mime = _read_image_b64(image_path)
    errors = []

    if gemini_api_key:
        try:
            raw = _call_gemini(image_b64, mime, gemini_api_key)
            return parse_layout_json(raw)
        except (requests.RequestException, LayoutParseError, KeyError, IndexError) as exc:
            errors.append(f"gemini: {exc}")

    if openrouter_api_key:
        try:
            raw = _call_openrouter(image_b64, mime, openrouter_api_key)
            return parse_layout_json(raw)
        except (requests.RequestException, LayoutParseError, KeyError, IndexError) as exc:
            errors.append(f"openrouter: {exc}")

    raise ExtractionError("all vision providers failed: " + "; ".join(errors))
