"""Testable, model-independent post-processing of CLIP relative scores."""
from __future__ import annotations

from collections.abc import Sequence
import math

from .taxonomy import CATEGORIES, PartCategory


def rank_scores(
    scores: Sequence[float],
    categories: Sequence[PartCategory] = CATEGORIES,
    top_k: int = 3,
) -> list[dict[str, str | float]]:
    """Rank normalized relative scores; these are NOT calibrated probabilities."""
    if len(scores) != len(categories) or len(scores) == 0:
        raise ValueError("scores must match the non-empty categories list")
    if top_k < 1:
        raise ValueError("top_k must be >= 1")
    if any(not math.isfinite(float(x)) or float(x) < 0 for x in scores):
        raise ValueError("scores must be finite and non-negative")
    total = sum(float(x) for x in scores)
    if total <= 0:
        raise ValueError("scores must contain a positive value")
    ranked = sorted(zip(categories, scores), key=lambda pair: -float(pair[1]))
    return [
        {"key": cat.key, "label_zh": cat.label_zh, "score": round(float(value) / total, 6)}
        for cat, value in ranked[:top_k]
    ]


def needs_human_review(candidates: Sequence[dict[str, str | float]],
                       min_top_score: float = 0.35,
                       min_margin: float = 0.12) -> bool:
    """Heuristic ranking ambiguity flag, NOT a model confidence calibration."""
    if not candidates:
        return True
    top = float(candidates[0]["score"])
    second = float(candidates[1]["score"]) if len(candidates) > 1 else 0.0
    return top < min_top_score or (top - second) < min_margin
