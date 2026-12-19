"""Gradio frontend for doodlecode: upload a sketch, review/edit the extracted
layout, get back a working HTML/CSS page.

Deployed free on Hugging Face Spaces. The vision API key is read from the
Space's secrets (server-side only) — never exposed to the browser.
"""

from __future__ import annotations

import json
from html import escape

import gradio as gr
import spaces

from doodlecode.codegen import generate_html
from doodlecode.parsing import LayoutParseError, parse_layout_json
from doodlecode.vision import ExtractionError, extract_layout


@spaces.GPU
def _zerogpu_startup_check() -> None:
    """Never called. doodlecode does no GPU work (it's all API calls), but
    Hugging Face's free ZeroGPU hardware refuses to start a Space with no
    @spaces.GPU function at all, so this exists only to satisfy that check."""
    return None


def extract(image_path: str | None) -> tuple[str, str]:
    if image_path is None:
        return "", "Upload a sketch first."
    try:
        layout = extract_layout(image_path)
    except ExtractionError as exc:
        return "", f"Extraction failed: {exc}"
    return json.dumps(layout.to_dict(), indent=2), "Layout extracted. Edit it below if needed, then generate."


def render(layout_json: str) -> tuple[str, str]:
    if not layout_json.strip():
        return "", "Nothing to render yet — extract a layout first."
    try:
        layout = parse_layout_json(layout_json)
    except LayoutParseError as exc:
        return "", f"Invalid layout JSON: {exc}"
    html = generate_html(layout)
    iframe = f'<iframe srcdoc="{escape(html)}" style="width:100%; height:500px; border:1px solid #ccc;"></iframe>'
    return iframe, "Rendered."


with gr.Blocks(title="doodlecode") as demo:
    gr.Markdown(
        "# doodlecode\n"
        "Upload a hand-drawn UI sketch (photo or scan). It's converted to a "
        "structured layout you can review and edit, then to a real HTML/CSS page. "
        "Free tier only — no paid APIs."
    )

    with gr.Row():
        with gr.Column():
            image_input = gr.Image(type="filepath", label="Sketch")
            extract_btn = gr.Button("1. Extract layout", variant="primary")
            layout_box = gr.Code(label="Layout JSON (editable)", language="json", lines=16)
            render_btn = gr.Button("2. Generate page", variant="primary")
            status = gr.Markdown()
        with gr.Column():
            preview = gr.HTML(label="Preview")

    extract_btn.click(fn=extract, inputs=image_input, outputs=[layout_box, status])
    render_btn.click(fn=render, inputs=layout_box, outputs=[preview, status])

if __name__ == "__main__":
    demo.launch()
