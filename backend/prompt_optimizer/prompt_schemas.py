from typing import Any, Literal
from pydantic import BaseModel, Field


AgentName = Literal["langchain", "crewai", "autogen"]


class PromptAnalyzeRequest(BaseModel):
    prompt: str | None = Field(default=None, max_length=30000)


class PromptOptimizeRequest(BaseModel):
    strategy: str = "clarity improvement"
    sections: list[str] = Field(default_factory=list)
    prompt: str | None = Field(default=None, max_length=30000)


class BenchmarkRequest(BaseModel):
    questions: list[str] = Field(default_factory=list, max_length=20)
    version_id: str | None = None
    runs_per_question: int = Field(default=1, ge=1, le=3)


class ActivateRequest(BaseModel):
    automatic: bool = False
    min_quality: float = Field(default=65, ge=0, le=100)
    min_improvement: float = Field(default=2, ge=-100, le=100)


class PromptVersion(BaseModel):
    id: str
    agent: str
    version: int
    prompt: str
    created_at: str
    previous_version: str | None = None
    strategy: str = "baseline"
    explanation: str = ""
    evaluation: dict[str, Any] = Field(default_factory=dict)
    benchmark: dict[str, Any] = Field(default_factory=dict)
    approval_status: str = "baseline"
    active: bool = False
    immutable: bool = False


class PromptCompareResponse(BaseModel):
    agent: str
    baseline: dict[str, Any]
    candidate: dict[str, Any] | None = None
    metrics: dict[str, Any] = Field(default_factory=dict)

