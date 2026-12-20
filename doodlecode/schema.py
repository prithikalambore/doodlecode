"""The structured layout schema every sketch is extracted into.

Coordinates are normalized to [0, 1] (fraction of image width/height) so a
layout is independent of the source photo's resolution or aspect ratio.
"""

from __future__ import annotations

from dataclasses import dataclass, field

COMPONENT_TYPES = frozenset(
    {
        "heading",
        "text",
        "button",
        "input",
        "image",
        "nav",
        "link",
        "icon",
        "checkbox",
        "container",
    }
)


@dataclass
class LayoutBox:
    type: str
    label: str
    x: float
    y: float
    width: float
    height: float

    def __post_init__(self) -> None:
        if self.type not in COMPONENT_TYPES:
            raise ValueError(f"unknown component type: {self.type!r}")
        for name in ("x", "y", "width", "height"):
            value = getattr(self, name)
            setattr(self, name, min(1.0, max(0.0, float(value))))
        # A box can't extend past the sketch's own edges, no matter what the
        # vision model reported — clamp so x+width and y+height stay <= 1.
        self.width = min(self.width, 1.0 - self.x)
        self.height = min(self.height, 1.0 - self.y)


@dataclass
class Layout:
    boxes: list[LayoutBox] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {"boxes": [vars(b) for b in self.boxes]}
