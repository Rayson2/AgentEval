from __future__ import annotations
import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path


class EvaluationDatabase:
    def __init__(self, url: str = "sqlite:///./data/evaluations.db"):
        filename = url.removeprefix("sqlite:///")
        self.path = Path(filename); self.path.parent.mkdir(parents=True, exist_ok=True)
        self.connection = sqlite3.connect(self.path, check_same_thread=False)
        self.connection.row_factory = sqlite3.Row
        self.connection.executescript("""CREATE TABLE IF NOT EXISTS experiments (id TEXT PRIMARY KEY, dataset TEXT NOT NULL, config TEXT NOT NULL, status TEXT NOT NULL, created_at TEXT NOT NULL, summary TEXT); CREATE TABLE IF NOT EXISTS evaluation_runs (id INTEGER PRIMARY KEY AUTOINCREMENT, experiment_id TEXT NOT NULL, agent TEXT NOT NULL, question_id TEXT, prompt_version TEXT, success INTEGER, execution_time REAL, result TEXT, created_at TEXT NOT NULL); CREATE TABLE IF NOT EXISTS reviews (id INTEGER PRIMARY KEY AUTOINCREMENT, experiment_id TEXT NOT NULL, reviewer TEXT, decision TEXT, notes TEXT, created_at TEXT NOT NULL); CREATE INDEX IF NOT EXISTS idx_runs_experiment ON evaluation_runs(experiment_id);""")
        self.connection.commit()
    def create_experiment(self, experiment_id, dataset, config):
        self.connection.execute("INSERT INTO experiments VALUES (?, ?, ?, ?, ?, ?)", (experiment_id, dataset, json.dumps(config), "running", datetime.now(timezone.utc).isoformat(), None)); self.connection.commit()
    def add_run(self, experiment_id, agent, question_id, prompt_version, result):
        self.connection.execute("INSERT INTO evaluation_runs (experiment_id,agent,question_id,prompt_version,success,execution_time,result,created_at) VALUES (?,?,?,?,?,?,?,?)", (experiment_id, agent, question_id, prompt_version, int(bool(result.get("success"))), result.get("execution_time"), json.dumps(result), datetime.now(timezone.utc).isoformat())); self.connection.commit()
    def finish(self, experiment_id, status, summary): self.connection.execute("UPDATE experiments SET status=?,summary=? WHERE id=?", (status, json.dumps(summary), experiment_id)); self.connection.commit()
    def get(self, experiment_id):
        row = self.connection.execute("SELECT * FROM experiments WHERE id=?", (experiment_id,)).fetchone()
        if not row: return None
        result = dict(row); result["config"] = json.loads(result["config"]); result["summary"] = json.loads(result["summary"] or "null"); result["runs"] = [dict(item) for item in self.connection.execute("SELECT * FROM evaluation_runs WHERE experiment_id=?", (experiment_id,))]; return result
    def list(self):
        results = []
        for row in self.connection.execute("SELECT * FROM experiments ORDER BY created_at DESC"):
            item = dict(row)
            item["config"] = json.loads(item["config"])
            item["summary"] = json.loads(item["summary"] or "null")
            results.append(item)
        return results
    def review(self, experiment_id, reviewer, decision, notes): self.connection.execute("INSERT INTO reviews (experiment_id,reviewer,decision,notes,created_at) VALUES (?,?,?,?,?)", (experiment_id, reviewer, decision, notes, datetime.now(timezone.utc).isoformat())); self.connection.commit()

