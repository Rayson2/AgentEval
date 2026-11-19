from .statistics import percentage_improvement

def compare_summaries(original: dict, optimized: dict) -> dict:
    old = original.get("mean")
    new = optimized.get("mean")
    return {"original": original, "optimized": optimized, "absolute_difference": round(new - old, 4) if old is not None and new is not None else None, "percentage_improvement": percentage_improvement(old, new), "statistical_significance": "not evaluated; insufficient paired sample metadata"}

