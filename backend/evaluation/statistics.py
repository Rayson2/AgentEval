from __future__ import annotations
import math
from statistics import mean, median, stdev


def summarize(values: list[float]) -> dict:
    if not values: return {"count": 0, "mean": None, "median": None, "standard_deviation": None, "minimum": None, "maximum": None, "success_rate": 0.0}
    return {"count": len(values), "mean": round(mean(values), 4), "median": round(median(values), 4), "standard_deviation": round(stdev(values), 4) if len(values) > 1 else 0.0, "minimum": min(values), "maximum": max(values), "success_rate": 1.0}


def percentage_improvement(original: float | None, optimized: float | None) -> float | None:
    if original is None or optimized is None: return None
    return 100.0 if original == 0 and optimized > 0 else (0.0 if original == 0 else round((optimized - original) / original * 100, 3))

