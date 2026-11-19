
from contextlib import asynccontextmanager
import httpx
from fastapi import FastAPI, HTTPException, UploadFile, File
from pathlib import Path
import shutil
from fastapi.middleware.cors import CORSMiddleware
from core.settings import MODEL_NAME, OLLAMA_URL
from schemas.research import ResearchRequest, ResearchResponse
from services.research_service import (
    execute_autogen_research,
    execute_crewai_research,
    execute_research,
)
from prompt_optimizer.prompt_schemas import AgentName, ActivateRequest, BenchmarkRequest, PromptAnalyzeRequest, PromptOptimizeRequest
from prompt_optimizer.optimization_service import OptimizationService
from prompt_optimizer.prompt_validator import validate_prompt
from schemas.evaluation import DatasetRequest, EvaluationRunRequest, ReviewRequest
from services.evaluation_service import EvaluationService
from core.settings import EVALUATION_ENABLED


# Application lifespan
@asynccontextmanager
async def lifespan(app: FastAPI):
    print("Starting Agent Research API...")
    yield
    print("Shutting down Agent Research API...")


# FastAPI application
app = FastAPI(
    title="Local Agent Research API",
    description="Open-ended research using LangChain and Qwen3",
    version="1.0.0",
    lifespan=lifespan
)
prompt_service = OptimizationService()
evaluation_service = EvaluationService()
DOCUMENT_DIR = Path(__file__).resolve().parent / "datasets" / "documents"
ALLOWED_DOCUMENT_SUFFIXES = {".md", ".txt"}


# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


# Root endpoint
@app.get("/")
async def root():
    return {
        "application": "Local Agent Research API",
        "status": "running",
        "framework": "LangChain",
        "model": MODEL_NAME
    }


# Health check endpoint
@app.get("/api/health")
async def health():
    try:
        async with httpx.AsyncClient(timeout=2.0) as client:
            response = await client.get(
                f"{OLLAMA_URL}/api/tags"
            )
            response.raise_for_status()

        return {
            "status": "healthy",
            "framework": "LangChain",
            "model": MODEL_NAME,
            "ollama": "connected"
        }

    except Exception:
        return {
            "status": "degraded",
            "framework": "LangChain",
            "model": MODEL_NAME,
            "ollama": "disconnected"
        }


@app.get("/api/documents", tags=["Evidence Library"])
async def list_documents():
    DOCUMENT_DIR.mkdir(parents=True, exist_ok=True)
    documents = []
    for path in sorted(DOCUMENT_DIR.rglob("*")):
        if path.is_file() and path.suffix.lower() in ALLOWED_DOCUMENT_SUFFIXES:
            stat = path.stat()
            documents.append({"id": path.relative_to(DOCUMENT_DIR).as_posix(), "name": path.name, "size": stat.st_size, "modified_at": stat.st_mtime})
    return {"documents": documents}


@app.post("/api/documents", tags=["Evidence Library"])
async def upload_document(file: UploadFile = File(...)):
    DOCUMENT_DIR.mkdir(parents=True, exist_ok=True)
    filename = Path(file.filename or "").name
    suffix = Path(filename).suffix.lower()
    if not filename or suffix not in ALLOWED_DOCUMENT_SUFFIXES:
        raise HTTPException(status_code=415, detail="Only .md and .txt evidence files are supported.")
    destination = DOCUMENT_DIR / filename
    if destination.exists():
        raise HTTPException(status_code=409, detail="A document with that name already exists.")
    try:
        with destination.open("wb") as output:
            shutil.copyfileobj(file.file, output)
    except OSError as error:
        raise HTTPException(status_code=500, detail=f"Unable to save document: {error}")
    return {"id": filename, "name": filename, "size": destination.stat().st_size}


@app.delete("/api/documents/{document_id:path}", tags=["Evidence Library"])
async def delete_document(document_id: str):
    base = DOCUMENT_DIR.resolve()
    target = (base / document_id).resolve()
    if not target.is_relative_to(base) or target.suffix.lower() not in ALLOWED_DOCUMENT_SUFFIXES:
        raise HTTPException(status_code=400, detail="Invalid document ID.")
    if not target.is_file():
        raise HTTPException(status_code=404, detail="Document not found.")
    target.unlink()
    return {"deleted": True, "id": document_id}

# Research endpoint
@app.post(
    "/api/research/langchain",
    response_model=ResearchResponse,
    tags=["Research"]
)
async def run_langchain_research_endpoint(request: ResearchRequest):

    try:
        result = await execute_research(request.question)
        return result

    except TimeoutError:
        raise HTTPException(
            status_code=504,
            detail="Research exceeded the 25-second execution deadline."
        )

    except Exception as error:
        print("Research API error:", repr(error))

        raise HTTPException(
            status_code=500,
            detail="Research execution failed."
        )


@app.post(
    "/api/research/crewai",
    response_model=ResearchResponse,
    tags=["Research"]
)
async def run_crewai_research_endpoint(request: ResearchRequest):

    try:
        result = await execute_crewai_research(request.question)
        return result

    except TimeoutError:
        raise HTTPException(
            status_code=504,
            detail="Research exceeded the 25-second execution deadline."
        )

    except Exception as error:
        print("CrewAI research API error:", repr(error))

        raise HTTPException(
            status_code=500,
            detail="CrewAI research execution failed."
        )


@app.post(
    "/api/research/autogen",
    response_model=ResearchResponse,
    tags=["Research"]
)
async def run_autogen_research_endpoint(request: ResearchRequest):

    try:
        result = await execute_autogen_research(request.question)
        return result

    except TimeoutError:
        raise HTTPException(
            status_code=504,
            detail="Research exceeded the 25-second execution deadline."
        )

    except Exception as error:
        print("AutoGen research API error:", repr(error))

        raise HTTPException(
            status_code=500,
            detail="AutoGen research execution failed."
        )


def _check_agent(agent: str):
    if agent not in ("langchain", "crewai", "autogen"):
        raise HTTPException(status_code=404, detail="Unknown research agent")


@app.post("/api/prompts/{agent}/analyze", tags=["Prompt Optimization"])
async def analyze_prompt(agent: str, request: PromptAnalyzeRequest = PromptAnalyzeRequest()):
    _check_agent(agent)
    return prompt_service.analyze(agent, request.prompt)


@app.post("/api/prompts/{agent}/optimize", tags=["Prompt Optimization"])
async def optimize_prompt(agent: str, request: PromptOptimizeRequest):
    _check_agent(agent)
    try:
        return prompt_service.optimize(agent, request.strategy, request.sections, request.prompt)
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error))


@app.post("/api/prompts/{agent}/benchmark", tags=["Prompt Optimization"])
async def benchmark_prompt(agent: str, request: BenchmarkRequest):
    _check_agent(agent)
    if request.version_id and not prompt_service.store.get(agent, request.version_id):
        raise HTTPException(status_code=404, detail="Prompt version not found")
    return await prompt_service.benchmark(agent, request)


@app.get("/api/prompts/{agent}/versions", tags=["Prompt Optimization"])
async def list_prompt_versions(agent: str):
    _check_agent(agent)
    return {"agent": agent, "versions": [v.model_dump() for v in prompt_service.store.list(agent)]}


@app.get("/api/prompts/{agent}/versions/{version_id}", tags=["Prompt Optimization"])
async def get_prompt_version(agent: str, version_id: str):
    _check_agent(agent)
    version = prompt_service.store.get(agent, version_id)
    if not version: raise HTTPException(status_code=404, detail="Prompt version not found")
    return version


@app.post("/api/prompts/{agent}/activate/{version_id}", tags=["Prompt Optimization"])
async def activate_prompt(agent: str, version_id: str, request: ActivateRequest = ActivateRequest()):
    _check_agent(agent)
    version = prompt_service.store.get(agent, version_id)
    if not version: raise HTTPException(status_code=404, detail="Prompt version not found")
    if not validate_prompt(version.prompt)["valid"]: raise HTTPException(status_code=422, detail="Prompt failed validation")
    if request.automatic:
        comparison = prompt_service.compare(agent)
        metrics = comparison.get("metrics", {})
        if not version.benchmark or metrics.get("optimized_score", 0) < request.min_quality or metrics.get("performance_improvement_percent", 0) < request.min_improvement:
            raise HTTPException(status_code=409, detail="Acceptance thresholds or benchmark evidence not met")
    activated = prompt_service.store.activate(agent, version_id, "approved" if not request.automatic else "auto-approved")
    return activated


@app.post("/api/prompts/{agent}/rollback/{version_id}", tags=["Prompt Optimization"])
async def rollback_prompt(agent: str, version_id: str):
    _check_agent(agent)
    version = prompt_service.store.get(agent, version_id)
    if not version: raise HTTPException(status_code=404, detail="Prompt version not found")
    return prompt_service.store.activate(agent, version_id, "rollback-approved")


@app.get("/api/prompts/{agent}/compare", tags=["Prompt Optimization"])
async def compare_prompts(agent: str):
    _check_agent(agent)
    return prompt_service.compare(agent)


@app.get("/api/prompts/{agent}/active", tags=["Prompt Optimization"])
async def active_prompt(agent: str):
    _check_agent(agent)
    return prompt_service.store.active(agent)


def _evaluation_enabled():
    if not EVALUATION_ENABLED:
        raise HTTPException(status_code=503, detail="Evaluation is disabled by configuration")


@app.post("/api/evaluation/run", tags=["Evaluation"])
async def run_evaluation(request: EvaluationRunRequest):
    _evaluation_enabled()
    try:
        return await evaluation_service.run(request)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))


@app.post("/api/evaluation/benchmark", tags=["Evaluation"])
async def benchmark_evaluation(request: EvaluationRunRequest):
    _evaluation_enabled()
    return await run_evaluation(request)


@app.post("/api/evaluation/cancel/{evaluation_id}", tags=["Evaluation"])
async def cancel_evaluation(evaluation_id: str):
    _evaluation_enabled()
    result = evaluation_service.database.get(evaluation_id)
    if not result: raise HTTPException(status_code=404, detail="Evaluation not found")
    if result["status"] != "running": return {"evaluation_id": evaluation_id, "status": result["status"], "cancelled": False}
    evaluation_service.database.finish(evaluation_id, "cancelled", result.get("summary") or {})
    return {"evaluation_id": evaluation_id, "status": "cancelled", "cancelled": True}


@app.get("/api/evaluation/results", tags=["Evaluation"])
async def evaluation_results():
    _evaluation_enabled()
    return {"results": evaluation_service.database.list()}


@app.get("/api/evaluation/results/{evaluation_id}", tags=["Evaluation"])
async def evaluation_result(evaluation_id: str):
    _evaluation_enabled(); result = evaluation_service.database.get(evaluation_id)
    if not result: raise HTTPException(status_code=404, detail="Evaluation not found")
    return result


@app.get("/api/evaluation/compare", tags=["Evaluation"])
async def compare_evaluation(evaluation_id: str):
    _evaluation_enabled(); result = evaluation_service.compare(evaluation_id)
    if result is None: raise HTTPException(status_code=404, detail="Evaluation not found")
    return {"evaluation_id": evaluation_id, "agents": result}


@app.get("/api/evaluation/rankings", tags=["Evaluation"])
async def evaluation_rankings(evaluation_id: str | None = None):
    _evaluation_enabled()
    experiments = [evaluation_service.database.get(evaluation_id)] if evaluation_id else [evaluation_service.database.get(item["id"]) for item in evaluation_service.database.list()]
    rankings = []
    for experiment in experiments:
        if not experiment or not experiment.get("summary"): continue
        for agent, summary in experiment["summary"].items(): rankings.append({"agent": agent, **summary.get("statistics", {})})
    return {"methodology": "Ranked by the configured weighted score over available metrics; missing metrics are excluded.", "rankings": sorted(rankings, key=lambda item: item.get("mean") or -1, reverse=True)}


@app.get("/api/evaluation/metrics", tags=["Evaluation"])
async def evaluation_metrics():
    from evaluation.metrics import METRIC_NAMES
    return {"metrics": METRIC_NAMES}


@app.get("/api/evaluation/datasets", tags=["Evaluation"])
async def evaluation_datasets(): return {"datasets": evaluation_service.datasets.list()}


@app.post("/api/evaluation/datasets", tags=["Evaluation"])
async def create_evaluation_dataset(request: DatasetRequest): return evaluation_service.datasets.create(request.model_dump(exclude_none=True))


@app.get("/api/evaluation/datasets/{dataset_id}", tags=["Evaluation"])
async def get_evaluation_dataset(dataset_id: str):
    dataset = evaluation_service.datasets.get(dataset_id)
    if not dataset: raise HTTPException(status_code=404, detail="Dataset not found")
    return dataset


@app.put("/api/evaluation/datasets/{dataset_id}", tags=["Evaluation"])
async def update_evaluation_dataset(dataset_id: str, request: DatasetRequest):
    if not evaluation_service.datasets.get(dataset_id): raise HTTPException(status_code=404, detail="Dataset not found")
    dataset = request.model_dump(exclude_none=True); dataset["id"] = dataset_id; dataset["version"] = dataset.get("version", 1) + 1
    return evaluation_service.datasets.save(dataset)


@app.delete("/api/evaluation/datasets/{dataset_id}", tags=["Evaluation"])
async def delete_evaluation_dataset(dataset_id: str):
    if not evaluation_service.datasets.delete(dataset_id): raise HTTPException(status_code=404, detail="Dataset not found or protected")
    return {"deleted": True}


@app.post("/api/evaluation/results/{evaluation_id}/review", tags=["Evaluation"])
async def review_evaluation(evaluation_id: str, request: ReviewRequest):
    if not evaluation_service.database.get(evaluation_id): raise HTTPException(status_code=404, detail="Evaluation not found")
    evaluation_service.database.review(evaluation_id, request.reviewer, request.decision, request.notes)
    return {"status": "recorded", "evaluation_id": evaluation_id}
