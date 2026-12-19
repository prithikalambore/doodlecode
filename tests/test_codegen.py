from doodlecode.codegen import generate_html
from doodlecode.schema import Layout, LayoutBox


def test_generate_html_contains_doctype_and_canvas():
    html = generate_html(Layout(boxes=[]))
    assert html.startswith("<!DOCTYPE html>")
    assert 'class="doodlecode-canvas"' in html


def test_generate_html_renders_button():
    layout = Layout(boxes=[LayoutBox(type="button", label="Submit", x=0.1, y=0.8, width=0.2, height=0.08)])
    html = generate_html(layout)
    assert "<button" in html
    assert "Submit" in html
    assert "left:10.00%" in html
    assert "top:80.00%" in html


def test_generate_html_escapes_label():
    layout = Layout(boxes=[LayoutBox(type="text", label="<script>alert(1)</script>", x=0, y=0, width=0.1, height=0.1)])
    html = generate_html(layout)
    assert "<script>alert(1)</script>" not in html
    assert "&lt;script&gt;" in html


def test_generate_html_button_defaults_label_when_empty():
    layout = Layout(boxes=[LayoutBox(type="button", label="", x=0, y=0, width=0.1, height=0.1)])
    html = generate_html(layout)
    assert ">Button<" in html


def test_generate_html_container_without_label_has_no_box_label_div():
    layout = Layout(boxes=[LayoutBox(type="container", label="", x=0, y=0, width=0.1, height=0.1)])
    html = generate_html(layout)
    assert "box-label" not in html


def test_generate_html_all_component_types_render_without_error():
    from doodlecode.schema import COMPONENT_TYPES

    boxes = [
        LayoutBox(type=t, label="x", x=0.0, y=0.0, width=0.1, height=0.1) for t in COMPONENT_TYPES
    ]
    html = generate_html(Layout(boxes=boxes))
    assert html.count('<div class="doodlecode-box') == len(COMPONENT_TYPES)
