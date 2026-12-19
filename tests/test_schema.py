import pytest

from doodlecode.schema import Layout, LayoutBox


def test_layout_box_valid():
    box = LayoutBox(type="heading", label="Welcome", x=0.1, y=0.1, width=0.5, height=0.1)
    assert box.type == "heading"


def test_layout_box_invalid_type_raises():
    with pytest.raises(ValueError):
        LayoutBox(type="not-a-type", label="", x=0, y=0, width=1, height=1)


def test_layout_box_clamps_coords():
    box = LayoutBox(type="text", label="", x=-1, y=2, width=0.5, height=0.5)
    assert box.x == 0.0
    assert box.y == 1.0


def test_layout_to_dict():
    layout = Layout(boxes=[LayoutBox(type="button", label="Go", x=0, y=0, width=0.2, height=0.1)])
    d = layout.to_dict()
    assert d["boxes"][0]["type"] == "button"
    assert d["boxes"][0]["label"] == "Go"
