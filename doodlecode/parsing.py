"""Turns a vision model's raw text response into a validated Layout.

Kept separate from the API-calling code so it can be unit tested against
fixed sample strings, without needing a network call or an API key.
"""

from __future__ import annotations

import json
import re

from .schema import Layout, LayoutBox

_CODE_FENCE = re.compile(r"^```(?:json)?\s*|\s*```$", re.MULTILINE)


class LayoutParseError(ValueError):
    pass


def extract_json_block(text: str) -> str:
    """Strips markdown code fences and surrounding prose some models add."""
    stripped = _CODE_FENCE.sub("", text.strip())
    start = stripped.find("{")
    end = stripped.rfind("}")
    if start == -1 or end == -1 or end < start:
        raise LayoutParseError(f"no JSON object found in response: {text!r}")
    return stripped[start : end + 1]


def parse_layout_json(text: str) -> Layout:
    raw = extract_json_block(text)
    try:
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise LayoutParseError(f"invalid JSON from model: {exc}") from exc

    boxes_data = data.get("boxes")
    if not isinstance(boxes_data, list):
        raise LayoutParseError("expected a top-level 'boxes' list")

    boxes = []
    for i, item in enumerate(boxes_data):
        try:
            boxes.append(
                LayoutBox(
                    type=item["type"],
                    label=item.get("label", ""),
                    x=item["x"],
                    y=item["y"],
                    width=item["width"],
                    height=item["height"],
                )
            )
        except (KeyError, TypeError, ValueError) as exc:
            raise LayoutParseError(f"box {i} is invalid: {exc}") from exc

    return Layout(boxes=boxes)
