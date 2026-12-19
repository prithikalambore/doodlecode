import pytest

from doodlecode.parsing import LayoutParseError, extract_json_block, parse_layout_json


def test_extract_json_block_plain():
    assert extract_json_block('{"boxes": []}') == '{"boxes": []}'


def test_extract_json_block_with_markdown_fence():
    text = '```json\n{"boxes": []}\n```'
    assert extract_json_block(text) == '{"boxes": []}'


def test_extract_json_block_with_surrounding_prose():
    text = 'Here is the layout:\n{"boxes": []}\nLet me know if you need changes.'
    assert extract_json_block(text) == '{"boxes": []}'


def test_extract_json_block_no_json_raises():
    with pytest.raises(LayoutParseError):
        extract_json_block("I can't see any UI elements in this image.")


def test_parse_layout_json_valid():
    text = '{"boxes": [{"type": "button", "label": "Submit", "x": 0.1, "y": 0.8, "width": 0.2, "height": 0.08}]}'
    layout = parse_layout_json(text)
    assert len(layout.boxes) == 1
    assert layout.boxes[0].type == "button"
    assert layout.boxes[0].label == "Submit"


def test_parse_layout_json_clamps_out_of_range_coords():
    text = '{"boxes": [{"type": "text", "label": "x", "x": 1.5, "y": -0.2, "width": 0.3, "height": 0.1}]}'
    layout = parse_layout_json(text)
    assert layout.boxes[0].x == 1.0
    assert layout.boxes[0].y == 0.0


def test_parse_layout_json_unknown_type_raises():
    text = '{"boxes": [{"type": "sparkle", "label": "", "x": 0, "y": 0, "width": 0.1, "height": 0.1}]}'
    with pytest.raises(LayoutParseError):
        parse_layout_json(text)


def test_parse_layout_json_missing_field_raises():
    text = '{"boxes": [{"type": "button", "x": 0, "y": 0, "width": 0.1}]}'
    with pytest.raises(LayoutParseError):
        parse_layout_json(text)


def test_parse_layout_json_not_a_dict_boxes_raises():
    with pytest.raises(LayoutParseError):
        parse_layout_json('{"boxes": "not a list"}')


def test_parse_layout_json_malformed_json_raises():
    with pytest.raises(LayoutParseError):
        parse_layout_json("{not json at all")
