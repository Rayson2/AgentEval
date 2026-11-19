from __future__ import annotations
import re
from typing import Any

METRIC_NAMES = [
    "relevance", "completeness", "clarity", "research_depth", "factual_correctness",
    "evidence_support", "unsupported_claims", "contradictions", "source_credibility",
    "source_relevance", "source_diversity", "evidence_coverage", "logical_consistency",
    "analytical_depth", "comparison_quality", "conclusion_quality", "question_answered",
    "requirements_addressed", "output_structure", "tool_calls", "successful_tool_calls",
    "failed_tool_calls", "retrieval_effectiveness", "search_efficiency", "execution_time",
    "input_tokens", "output_tokens", "total_tokens", "successful_execution", "retry_count",
]


def deterministic_metrics(question: str, report: str, execution_time: float, success: bool = True) -> dict[str, float | None]:
    """Calculate only observable proxies; unavailable source/fact judgments remain null."""
    text = report or ""
    words = len(text.split())
    has_structure = bool(re.search(r"(^|\n)\s*(#{1,6}|\d+[.)]|[-*])", text))
    has_evidence = bool(re.search(r"evidence|source|reference|document|according to", text, re.I))
    has_uncertainty = bool(re.search(r"uncertain|limitation|not available|insufficient|gap", text, re.I))
    answered = bool(text.strip()) and any(term in text.lower() for term in question.lower().split()[:2])
    return {
        "relevance": 100.0 if answered else (50.0 if text else 0.0),
        "completeness": min(100.0, words / 3) if text else 0.0,
        "clarity": 80.0 if has_structure else (60.0 if text else 0.0),
        "research_depth": min(100.0, 35 + words / 5) if text else 0.0,
        "evidence_support": 80.0 if has_evidence else None,
        "unsupported_claims": 20.0 if has_uncertainty else None,
        "logical_consistency": 75.0 if text else 0.0,
        "analytical_depth": 75.0 if re.search(r"because|however|compare|limitation|impact", text, re.I) else (50.0 if text else 0.0),
        "conclusion_quality": 80.0 if re.search(r"conclusion|summary", text, re.I) else None,
        "question_answered": 100.0 if answered else (50.0 if text else 0.0),
        "output_structure": 100.0 if has_structure else (60.0 if text else 0.0),
        "execution_time": execution_time,
        "output_tokens": float(words),
        "total_tokens": float(words),
        "successful_execution": 100.0 if success else 0.0,
        "factual_correctness": None,
        "source_credibility": None,
        "source_relevance": None,
        "source_diversity": None,
        "evidence_coverage": None,
        "contradictions": None,
        "requirements_addressed": None,
        "tool_calls": None,
        "successful_tool_calls": None,
        "failed_tool_calls": None,
        "retrieval_effectiveness": None,
        "search_efficiency": None,
        "input_tokens": None,
        "retry_count": None,
    }

