"""Turns a validated Layout into HTML/CSS deterministically.

No LLM is involved in this step on purpose: freeform LLM code generation is
inconsistent run-to-run, and the Stanford Sketch2Code benchmark's failure
mode is layout understanding, not HTML syntax. Once the layout is correct,
templating it is a solved problem — so this step is boring by design.

Each box is absolutely positioned (as a % of the canvas) inside one relative
container, directly matching the sketch's bounding boxes. This is a
simplification, not a goal to grow into a flex/grid-inference engine.
"""

from __future__ import annotations

from html import escape

from .schema import Layout, LayoutBox

_TAG_BUILDERS = {
    "heading": lambda label: f"<h2>{escape(label)}</h2>",
    "text": lambda label: f"<p>{escape(label)}</p>",
    "button": lambda label: f"<button type=\"button\">{escape(label or 'Button')}</button>",
    "input": lambda label: f"<input type=\"text\" placeholder=\"{escape(label)}\">",
    "image": lambda label: f"<img alt=\"{escape(label)}\" src=\"https://placehold.co/200x120?text={escape(label or 'image')}\">",
    "nav": lambda label: f"<nav>{escape(label)}</nav>",
    "link": lambda label: f"<a href=\"#\">{escape(label or 'Link')}</a>",
    "icon": lambda label: f"<span class=\"icon\" title=\"{escape(label)}\">■</span>",
    "checkbox": lambda label: f"<label><input type=\"checkbox\"> {escape(label)}</label>",
    "container": lambda label: f"<div class=\"box-label\">{escape(label)}</div>" if label else "",
}

BASE_CSS = """
:root { color-scheme: light; }
body { margin: 0; background: #fff; color: #111; }
.doodlecode-canvas { position: relative; width: 100%; aspect-ratio: 4 / 3; border: 1px solid #ccc; background: #fff; }
.doodlecode-box { position: absolute; box-sizing: border-box; padding: 4px; overflow: hidden; display: flex; align-items: center; }
.doodlecode-box.container { border: 1px dashed #999; }
.doodlecode-box img { width: 100%; height: 100%; object-fit: cover; }
.doodlecode-box button { width: 100%; height: 100%; }
.doodlecode-box input[type="text"] { width: 100%; height: 100%; }
.doodlecode-box h2 { margin: 0; line-height: 1.2; font-size: 18px; overflow-wrap: anywhere; }
.doodlecode-box p { margin: 0; line-height: 1.2; font-size: 14px; overflow-wrap: anywhere; }
"""


def _box_html(box: LayoutBox) -> str:
    inner = _TAG_BUILDERS[box.type](box.label)
    style = (
        f"left:{box.x * 100:.2f}%; top:{box.y * 100:.2f}%; "
        f"width:{box.width * 100:.2f}%; height:{box.height * 100:.2f}%;"
    )
    return f'<div class="doodlecode-box {box.type}" style="{style}">{inner}</div>'


def generate_html(layout: Layout, title: str = "doodlecode preview") -> str:
    boxes_html = "\n    ".join(_box_html(b) for b in layout.boxes)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>{escape(title)}</title>
  <style>{BASE_CSS}</style>
</head>
<body>
  <div class="doodlecode-canvas">
    {boxes_html}
  </div>
</body>
</html>
"""
