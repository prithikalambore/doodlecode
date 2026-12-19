"""Runs doodlecode's eval harness against eval_dataset/ and prints per-case and
mean layout-similarity scores.

Requires GEMINI_API_KEY (or OPENROUTER_API_KEY) in the environment — load a
.env file first, e.g.: set -a; source .env; set +a; python scripts/run_eval.py

Run: python scripts/run_eval.py [dataset_dir]
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from doodlecode.eval import evaluate_dataset


def main() -> None:
    dataset_dir = sys.argv[1] if len(sys.argv) > 1 else str(Path(__file__).resolve().parent.parent / "eval_dataset")
    results = evaluate_dataset(dataset_dir)

    if not results:
        print(f"No eval cases found in {dataset_dir}")
        return

    for case in results:
        status = f"error: {case.error}" if case.error else f"gt={case.gt_count} pred={case.pred_count}"
        print(f"{case.name:<12} score={case.score:.3f}  ({status})")

    mean = sum(c.score for c in results) / len(results)
    print(f"\nmean layout-similarity: {mean:.3f}  ({len(results)} cases)")


if __name__ == "__main__":
    main()
