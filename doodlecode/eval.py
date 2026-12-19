"""Layout-similarity scoring: how close an extracted layout is to a hand-
labeled ground truth, following the same spirit as the Stanford Sketch2Code
benchmark's layout-similarity metric (arXiv 2410.16232).

Each ground-truth box is greedily matched to the best same-type predicted box
by IoU (intersection-over-union of their normalized bounding boxes). The score
is the sum of matched IoUs divided by max(len(ground truth), len(predicted)),
so both missing boxes and hallucinated extra boxes are penalized.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from .parsing import parse_layout_json
from .schema import Layout, LayoutBox
from .vision import ExtractionError, extract_layout


def iou(a: LayoutBox, b: LayoutBox) -> float:
    ax1, ay1, ax2, ay2 = a.x, a.y, a.x + a.width, a.y + a.height
    bx1, by1, bx2, by2 = b.x, b.y, b.x + b.width, b.y + b.height

    inter_w = max(0.0, min(ax2, bx2) - max(ax1, bx1))
    inter_h = max(0.0, min(ay2, by2) - max(ay1, by1))
    inter_area = inter_w * inter_h

    union = a.width * a.height + b.width * b.height - inter_area
    return inter_area / union if union > 0 else 0.0


def match_boxes(gt_boxes: list[LayoutBox], pred_boxes: list[LayoutBox]) -> list[tuple[int, int, float]]:
    available = list(enumerate(pred_boxes))
    matches = []
    for gt_idx, gt_box in enumerate(gt_boxes):
        candidates = [(p_idx, iou(gt_box, p_box)) for p_idx, p_box in available if p_box.type == gt_box.type]
        if not candidates:
            continue
        best_idx, best_iou = max(candidates, key=lambda c: c[1])
        if best_iou > 0:
            matches.append((gt_idx, best_idx, best_iou))
            available = [(i, b) for i, b in available if i != best_idx]
    return matches


def layout_similarity(ground_truth: Layout, predicted: Layout) -> float:
    if not ground_truth.boxes and not predicted.boxes:
        return 1.0
    matches = match_boxes(ground_truth.boxes, predicted.boxes)
    denom = max(len(ground_truth.boxes), len(predicted.boxes))
    return sum(m[2] for m in matches) / denom if denom else 1.0


@dataclass
class EvalCase:
    name: str
    score: float
    gt_count: int
    pred_count: int
    error: str | None = None


def evaluate_dataset(
    dataset_dir: str,
    gemini_api_key: str | None = None,
    openrouter_api_key: str | None = None,
) -> list[EvalCase]:
    results = []
    for json_path in sorted(Path(dataset_dir).glob("*.json")):
        name = json_path.stem
        image_path = next(
            (p for ext in ("png", "jpg", "jpeg") if (p := json_path.with_suffix(f".{ext}")).exists()),
            None,
        )
        if image_path is None:
            continue

        ground_truth = parse_layout_json(json_path.read_text())
        try:
            predicted = extract_layout(str(image_path), gemini_api_key, openrouter_api_key)
        except ExtractionError as exc:
            results.append(EvalCase(name=name, score=0.0, gt_count=len(ground_truth.boxes), pred_count=0, error=str(exc)))
            continue

        score = layout_similarity(ground_truth, predicted)
        results.append(EvalCase(name=name, score=score, gt_count=len(ground_truth.boxes), pred_count=len(predicted.boxes)))
    return results
