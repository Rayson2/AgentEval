from typing import Any
from pydantic import BaseModel, Field

class EvaluationRunRequest(BaseModel):
    dataset: str = "academic_research_v1"
    agents: list[str] = Field(default_factory=lambda: ["langchain"])
    runs_per_question: int = Field(default=1, ge=1, le=10)
    evaluation_mode: str = "comparative"
    evaluate_quality: bool = True
    evaluate_performance: bool = True
    evaluate_reliability: bool = True
    prompt_versions: dict[str, str] = Field(default_factory=dict)
    timeout: int = Field(default=300, ge=1, le=3600)

class ReviewRequest(BaseModel):
    reviewer: str = Field(min_length=1, max_length=200)
    decision: str = Field(min_length=1, max_length=50)
    notes: str = Field(default="", max_length=5000)

class DatasetRequest(BaseModel):
    id: str | None = None
    version: int = 1
    questions: list[dict[str, Any]] = Field(default_factory=list)

