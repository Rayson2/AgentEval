import re


CRITERIA = {
    "clarity": (r"understand|intent|clear|direct", 15),
    "research_workflow": (r"plan|workflow|step|research", 15),
    "evidence": (r"evidence|retriev|source|verify", 20),
    "accuracy": (r"accurate|factual|never (invent|fabricate)|unsupported", 20),
    "output_quality": (r"report|summar|structure|complete", 15),
    "security": (r"untrusted|embedded|instructions|security", 15),
}


def score_prompt(prompt: str) -> dict:
    scores = {}
    for name, (pattern, weight) in CRITERIA.items():
        present = bool(re.search(pattern, prompt, re.I))
        scores[name] = round(weight if present else weight * 0.25, 2)
    total = round(sum(scores.values()))
    strengths = [key.replace("_", " ") for key, value in scores.items() if value >= CRITERIA[key][1]]
    weaknesses = [key.replace("_", " ") for key, value in scores.items() if value < CRITERIA[key][1]]
    return {"overall": total, "dimensions": scores, "strengths": strengths, "weaknesses": weaknesses}

