from __future__ import annotations
import json
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4


class DatasetManager:
    def __init__(self, root: Path | None = None):
        self.root = root or Path(__file__).resolve().parents[1] / "datasets" / "evaluation"
        self.root.mkdir(parents=True, exist_ok=True)
        self.default = self.root / "academic_research_v1.json"
        if not self.default.exists():
            self._write(self.default, {"id": "academic_research_v1", "version": 1, "questions": [
                {"id": "fl-security", "question": "What are the main security challenges in federated learning?", "category": "Factual research", "difficulty": "medium", "expected_criteria": ["identify threats", "use evidence"]},
                {"id": "privacy-gaps", "question": "What research gaps exist in privacy-preserving machine learning?", "category": "Open-ended research", "difficulty": "hard", "expected_criteria": ["identify gaps", "explain limitations"]},
            ]})

    def _write(self, path, data): path.write_text(json.dumps(data, indent=2))
    def list(self): return [json.loads(path.read_text()) for path in self.root.glob("*.json")]
    def get(self, dataset_id):
        path = self.root / f"{dataset_id}.json"
        if not path.exists(): return None
        return json.loads(path.read_text())
    def save(self, dataset):
        dataset["updated_at"] = datetime.now(timezone.utc).isoformat()
        self._write(self.root / f"{dataset['id']}.json", dataset)
        return dataset
    def create(self, payload):
        payload = dict(payload); payload.setdefault("id", f"dataset_{uuid4().hex[:8]}"); payload.setdefault("version", 1); payload.setdefault("questions", []); return self.save(payload)
    def delete(self, dataset_id):
        path = self.root / f"{dataset_id}.json"
        if dataset_id == "academic_research_v1" or not path.exists(): return False
        path.unlink(); return True

