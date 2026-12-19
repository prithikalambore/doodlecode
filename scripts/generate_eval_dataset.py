"""Generates doodlecode's eval dataset: a handful of synthetic hand-drawn-style
UI sketches with exactly-matching ground-truth layout JSON.

No real photographed hand sketches exist for doodlecode yet, so this is a
disclosed proxy dataset (computer-drawn wireframes, not real hand drawings) —
good enough to sanity-check the vision extraction step's accuracy, but not a
substitute for testing on real sketches later.

Run: python scripts/generate_eval_dataset.py
"""

from __future__ import annotations

import json
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

OUT_DIR = Path(__file__).resolve().parent.parent / "eval_dataset"
IMG_SIZE = (800, 600)
random.seed(42)


def _font(size: int) -> ImageFont.ImageFont:
    try:
        return ImageFont.truetype("Helvetica.ttc", size)
    except OSError:
        return ImageFont.load_default()


def _wobbly_rect(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int], jitter: int = 3) -> None:
    """Draws a rectangle with slightly jittered corners, to look hand-drawn
    rather than a perfect computer-generated box."""
    x0, y0, x1, y1 = box
    corners = [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)]
    jittered = [(x + random.randint(-jitter, jitter), y + random.randint(-jitter, jitter)) for x, y in corners]
    draw.line(jittered, fill="black", width=2)


def _box_to_norm(box_px: tuple[int, int, int, int]) -> dict:
    x0, y0, x1, y1 = box_px
    w, h = IMG_SIZE
    return {"x": x0 / w, "y": y0 / h, "width": (x1 - x0) / w, "height": (y1 - y0) / h}


def make_case(name: str, elements: list[tuple[str, str, tuple[int, int, int, int]]]) -> None:
    """elements: list of (component_type, label, (x0, y0, x1, y1) in pixels)."""
    img = Image.new("RGB", IMG_SIZE, "white")
    draw = ImageDraw.Draw(img)
    boxes_json = []

    for comp_type, label, box_px in elements:
        _wobbly_rect(draw, box_px)
        if label:
            draw.text((box_px[0] + 6, box_px[1] + 6), label, fill="black", font=_font(16))
        entry = {"type": comp_type, "label": label, **_box_to_norm(box_px)}
        boxes_json.append(entry)

    OUT_DIR.mkdir(exist_ok=True)
    img.save(OUT_DIR / f"{name}.png")
    (OUT_DIR / f"{name}.json").write_text(json.dumps({"boxes": boxes_json}, indent=2))


def main() -> None:
    make_case(
        "login",
        [
            ("heading", "Login", (280, 60, 520, 110)),
            ("input", "Username", (200, 160, 600, 210)),
            ("input", "Password", (200, 240, 600, 290)),
            ("button", "Sign In", (300, 330, 500, 380)),
            ("link", "Forgot password?", (300, 400, 500, 430)),
        ],
    )
    make_case(
        "signup",
        [
            ("heading", "Sign Up", (270, 40, 530, 90)),
            ("input", "Name", (200, 130, 600, 175)),
            ("input", "Email", (200, 195, 600, 240)),
            ("input", "Password", (200, 260, 600, 305)),
            ("checkbox", "Agree to terms", (200, 330, 420, 365)),
            ("button", "Create Account", (280, 400, 520, 450)),
        ],
    )
    make_case(
        "navbar",
        [
            ("container", "", (20, 20, 780, 100)),
            ("icon", "", (40, 35, 90, 85)),
            ("link", "Home", (150, 45, 250, 80)),
            ("link", "About", (280, 45, 380, 80)),
            ("link", "Contact", (410, 45, 530, 80)),
            ("button", "Get Started", (610, 40, 760, 85)),
        ],
    )
    print(f"Wrote {len(list(OUT_DIR.glob('*.json')))} eval cases to {OUT_DIR}")


if __name__ == "__main__":
    main()
