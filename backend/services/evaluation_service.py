from evaluation.database import EvaluationDatabase
from evaluation.dataset_manager import DatasetManager
from evaluation.evaluation_runner import EvaluationRunner
from core.settings import EVALUATION_DATABASE_URL

class EvaluationService:
    def __init__(self):
        self.database = EvaluationDatabase(EVALUATION_DATABASE_URL)
        self.datasets = DatasetManager()
        self.runner = EvaluationRunner(self.database, self.datasets)
    async def run(self, request): return await self.runner.run(request)
    def compare(self, evaluation_id):
        result = self.database.get(evaluation_id)
        if not result: return None
        by_agent = {}
        for run in result["runs"]:
            by_agent.setdefault(run["agent"], []).append(__import__("json").loads(run["result"]))
        return {agent: {"statistics": __import__("json").loads(result["summary"] or "{}").get(agent, {}).get("statistics"), "runs": runs} for agent, runs in by_agent.items()}

