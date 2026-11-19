from .prompt_scorer import score_prompt
from .prompt_validator import validate_prompt


def analyze_prompt(prompt: str, history: list[dict] | None = None) -> dict:
    evaluation = score_prompt(prompt)
    validation = validate_prompt(prompt)
    history = history or []
    recurring = {}
    for item in history:
        for weakness in item.get("evaluation", {}).get("weaknesses", []):
            recurring[weakness] = recurring.get(weakness, 0) + 1
    evaluation["recurring_weaknesses"] = [key for key, count in recurring.items() if count > 1]
    return {"evaluation": evaluation, "validation": validation}

