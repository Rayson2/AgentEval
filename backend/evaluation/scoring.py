from typing import Mapping

DEFAULT_WEIGHTS = {"relevance": 0.18, "completeness": 0.15, "clarity": 0.10, "research_depth": 0.15, "evidence_support": 0.17, "logical_consistency": 0.10, "analytical_depth": 0.10, "question_answered": 0.05}


def validate_weights(weights: Mapping[str, float]) -> None:
    if not weights or any(value < 0 for value in weights.values()) or sum(weights.values()) <= 0:
        raise ValueError("Weights must contain non-negative values with a positive total.")


def weighted_score(metrics: Mapping[str, float | None], weights: Mapping[str, float] | None = None) -> dict:
    weights = dict(weights or DEFAULT_WEIGHTS)
    validate_weights(weights)
    available = {key: (float(metrics[key]), float(weight)) for key, weight in weights.items() if metrics.get(key) is not None}
    denominator = sum(weight for _, weight in available.values())
    score = sum(value * weight for value, weight in available.values()) / denominator if denominator else None
    return {"overall": round(score, 3) if score is not None else None, "metrics": dict(metrics), "weights": weights, "available_metrics": list(available), "methodology": "Weighted arithmetic mean over available 0-100 metrics; missing values are excluded and weights are renormalized."}

