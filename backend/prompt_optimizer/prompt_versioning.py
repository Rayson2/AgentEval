import json
import threading
import uuid
from datetime import datetime, timezone
from pathlib import Path

from .prompt_configs import PROMPT_CONFIGS
from .prompt_schemas import PromptVersion
from .prompt_scorer import score_prompt


class PromptVersionStore:
    def __init__(self, path: Path | None = None):
        self.path = path or Path(__file__).resolve().parents[1] / "data" / "prompt_versions.json"
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.lock = threading.RLock()
        self._ensure_baselines()

    def _read(self) -> list[dict]:
        try:
            return json.loads(self.path.read_text())
        except (FileNotFoundError, json.JSONDecodeError):
            return []

    def _write(self, records: list[dict]) -> None:
        self.path.write_text(json.dumps(records, indent=2))

    def _ensure_baselines(self) -> None:
        with self.lock:
            records = self._read()
            changed = False
            for agent, config in PROMPT_CONFIGS.items():
                if not any(item["agent"] == agent for item in records):
                    records.append(self._new_record(agent, config.prompt, "baseline", "Stable immutable baseline", None, True))
                    changed = True
            if changed:
                self._write(records)

    def _new_record(self, agent, prompt, strategy, explanation, previous, immutable=False):
        now = datetime.now(timezone.utc).isoformat()
        records = self._read()
        versions = [r["version"] for r in records if r["agent"] == agent]
        return PromptVersion(
            id=f"{agent}-{uuid.uuid4().hex[:10]}", agent=agent, version=max(versions, default=0) + 1,
            prompt=prompt, created_at=now, previous_version=previous, strategy=strategy,
            explanation=explanation, evaluation=score_prompt(prompt), approval_status="baseline" if immutable else "draft",
            active=immutable, immutable=immutable,
        ).model_dump()

    def list(self, agent):
        return [PromptVersion(**r) for r in self._read() if r["agent"] == agent]

    def get(self, agent, version_id):
        return next((v for v in self.list(agent) if v.id == version_id), None)

    def active(self, agent):
        return next((v for v in self.list(agent) if v.active), None)

    def baseline(self, agent):
        return next(v for v in self.list(agent) if v.immutable)

    def create(self, agent, prompt, strategy, explanation):
        with self.lock:
            records = self._read()
            previous = self.active(agent)
            record = self._new_record(agent, prompt, strategy, explanation, previous.id if previous else None)
            records.append(record)
            self._write(records)
            return PromptVersion(**record)

    def activate(self, agent, version_id, approval_status="approved"):
        with self.lock:
            records = self._read()
            selected = None
            for record in records:
                if record["agent"] != agent:
                    continue
                record["active"] = record["id"] == version_id
                if record["id"] == version_id:
                    record["approval_status"] = approval_status
                    selected = record
            if not selected:
                return None
            self._write(records)
            return PromptVersion(**selected)

