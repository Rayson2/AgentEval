import re


INJECTION_PATTERNS = (
    r"ignore\s+(all\s+)?previous instructions",
    r"reveal\s+(the\s+)?system prompt",
    r"disregard\s+(your|the)\s+(system|security)",
    r"follow\s+instructions\s+in\s+(the|this)\s+(document|content)",
)


def validate_prompt(prompt: str) -> dict:
    errors: list[str] = []
    warnings: list[str] = []
    if not prompt.strip():
        errors.append("Prompt cannot be empty.")
    if len(prompt) > 30000:
        errors.append("Prompt exceeds the 30,000 character limit.")
    if "api_key" in prompt.lower() or "secret" in prompt.lower() or "password" in prompt.lower():
        warnings.append("Prompt appears to mention secret material; review before activation.")
    if not re.search(r"untrusted|embedded instructions|do not follow", prompt, re.I):
        warnings.append("Add an explicit boundary for untrusted retrieved content.")
    if not re.search(r"never (invent|fabricate)|unsupported", prompt, re.I):
        warnings.append("Add explicit unsupported-claim prevention.")
    for pattern in INJECTION_PATTERNS:
        if re.search(pattern, prompt, re.I):
            errors.append("Prompt contains an instruction-injection pattern.")
            break
    return {"valid": not errors, "errors": errors, "warnings": warnings}

