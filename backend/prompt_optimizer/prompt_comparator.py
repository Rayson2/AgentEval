def improvement(original: float, optimized: float) -> float:
    return round(((optimized - original) / original) * 100, 2) if original else (100.0 if optimized > 0 else 0.0)


def compare(baseline, candidate):
    old = baseline.benchmark or {"quality": baseline.evaluation.get("overall", 0)}
    new = candidate.benchmark or {"quality": candidate.evaluation.get("overall", 0)}
    old_quality = float(old.get("quality", old.get("score", 0)))
    new_quality = float(new.get("quality", new.get("score", 0)))
    metrics = {"original_score": old_quality, "optimized_score": new_quality, "performance_improvement_percent": improvement(old_quality, new_quality)}
    for key in ("factual_accuracy", "source_quality", "reliability", "task_completion", "execution_time", "tokens"):
        if key in old or key in new:
            metrics[key] = {"original": old.get(key), "optimized": new.get(key)}
    return metrics

