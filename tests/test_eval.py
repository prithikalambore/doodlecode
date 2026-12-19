from doodlecode.eval import iou, layout_similarity, match_boxes
from doodlecode.schema import Layout, LayoutBox


def box(type_="button", x=0.0, y=0.0, width=0.2, height=0.1, label=""):
    return LayoutBox(type=type_, label=label, x=x, y=y, width=width, height=height)


def test_iou_identical_boxes_is_one():
    a = box(x=0.1, y=0.1, width=0.3, height=0.2)
    b = box(x=0.1, y=0.1, width=0.3, height=0.2)
    assert abs(iou(a, b) - 1.0) < 1e-9


def test_iou_disjoint_boxes_is_zero():
    a = box(x=0.0, y=0.0, width=0.1, height=0.1)
    b = box(x=0.5, y=0.5, width=0.1, height=0.1)
    assert iou(a, b) == 0.0


def test_iou_partial_overlap():
    a = box(x=0.0, y=0.0, width=0.2, height=0.2)
    b = box(x=0.1, y=0.0, width=0.2, height=0.2)
    # intersection: 0.1*0.2=0.02, union: 0.04+0.04-0.02=0.06
    assert abs(iou(a, b) - (0.02 / 0.06)) < 1e-9


def test_match_boxes_ignores_type_mismatch():
    gt = [box(type_="button")]
    pred = [box(type_="input", x=0.0, y=0.0, width=0.2, height=0.1)]
    assert match_boxes(gt, pred) == []


def test_match_boxes_picks_best_iou_same_type():
    gt = [box(type_="button", x=0.0, y=0.0, width=0.2, height=0.1)]
    pred = [
        box(type_="button", x=0.5, y=0.5, width=0.2, height=0.1),  # no overlap
        box(type_="button", x=0.0, y=0.0, width=0.2, height=0.1),  # perfect match
    ]
    matches = match_boxes(gt, pred)
    assert len(matches) == 1
    assert matches[0] == (0, 1, 1.0)


def test_layout_similarity_identical_layouts_is_one():
    boxes = [box(type_="heading", x=0.0, y=0.0, width=0.5, height=0.1), box(type_="button", x=0.1, y=0.5, width=0.2, height=0.1)]
    gt = Layout(boxes=boxes)
    pred = Layout(boxes=list(boxes))
    assert abs(layout_similarity(gt, pred) - 1.0) < 1e-9


def test_layout_similarity_both_empty_is_one():
    assert layout_similarity(Layout(boxes=[]), Layout(boxes=[])) == 1.0


def test_layout_similarity_penalizes_missing_boxes():
    gt = Layout(boxes=[box(), box(x=0.5, y=0.5)])
    pred = Layout(boxes=[box()])
    assert layout_similarity(gt, pred) == 0.5


def test_layout_similarity_penalizes_extra_boxes():
    gt = Layout(boxes=[box()])
    pred = Layout(boxes=[box(), box(x=0.5, y=0.5)])
    assert layout_similarity(gt, pred) == 0.5
