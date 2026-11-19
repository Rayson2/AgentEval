from __future__ import annotations
import asyncio
from uuid import uuid4
from evaluation.metrics import deterministic_metrics
from evaluation.scoring import weighted_score
from evaluation.statistics import summarize
from evaluation.evaluation_judge import judge_report
from prompt_optimizer.prompt_versioning import PromptVersionStore
from services.research_service import execute_research_for_agent

class EvaluationRunner:
    def __init__(self, database, datasets): self.database, self.datasets, self.prompts = database, datasets, PromptVersionStore()

    async def run(self, request):
        dataset = self.datasets.get(request.dataset)
        if not dataset: raise ValueError("Evaluation dataset not found")
        unknown = set(request.agents) - {"langchain", "crewai", "autogen"}
        if unknown: raise ValueError(f"Unknown agents: {', '.join(sorted(unknown))}")
        evaluation_id = f"eval_{uuid4().hex[:12]}"; self.database.create_experiment(evaluation_id, request.dataset, request.model_dump())
        per_agent = {agent: [] for agent in request.agents}
        try:
            for item in dataset.get("questions", []):
                for agent in request.agents:
                    version_id = request.prompt_versions.get(agent)
                    version = self.prompts.get(agent, version_id) if version_id else self.prompts.active(agent)
                    for _ in range(request.runs_per_question):
                        try:
                            result = await asyncio.wait_for(execute_research_for_agent(agent, item["question"], version.prompt), request.timeout)
                            metrics = deterministic_metrics(item["question"], result["report"], result["execution_time"], result["success"])
                            if request.evaluate_quality:
                                judged = judge_report(item["question"], result["report"])
                                metrics.update({key: value for key, value in judged.model_dump().items() if isinstance(value, (int, float))})
                                result["judge"] = judged.model_dump()
                            result["metrics"] = weighted_score(metrics); result["question_id"] = item.get("id")
                        except asyncio.TimeoutError:
                            result = {"success": False, "framework": agent, "question": item["question"], "report": "", "execution_time": request.timeout, "status": "timeout", "metrics": weighted_score({"successful_execution": 0.0})}
                        except Exception as error:
                            result = {"success": False, "framework": agent, "question": item["question"], "report": "", "execution_time": 0, "status": "failed", "error": str(error), "metrics": weighted_score({"successful_execution": 0.0})}
                        self.database.add_run(evaluation_id, agent, item.get("id"), version.id if version else None, result); per_agent[agent].append(result)
            summary = {}
            for agent, runs in per_agent.items():
                statistics = summarize([r["metrics"]["overall"] for r in runs if r["metrics"]["overall"] is not None])
                statistics["success_rate"] = round(sum(1 for run in runs if run.get("success")) / len(runs), 4) if runs else 0.0
                summary[agent] = {"statistics": statistics, "runs": len(runs), "failures": sum(1 for run in runs if not run.get("success"))}
            has_failures = any(item["failures"] for item in summary.values())
            self.database.finish(evaluation_id, "completed_with_failures" if has_failures else "completed", summary)
        except Exception:
            self.database.finish(evaluation_id, "failed", {}); raise
        return self.database.get(evaluation_id)

