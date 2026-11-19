from langchain_ollama import ChatOllama

from core.settings import (
	LANGCHAIN_CONTEXT_SIZE,
	LANGCHAIN_OUTPUT_TOKENS,
	LLM_TEMPERATURE,
	MODEL_NAME,
	OLLAMA_KEEP_ALIVE,
	OLLAMA_URL,
)

def get_llm(model_name: str | None = None, temperature: float | None = None):
    return ChatOllama(
        model=model_name or MODEL_NAME,
        base_url=OLLAMA_URL,
        temperature=LLM_TEMPERATURE if temperature is None else temperature,
        # ChatOllama serializes reasoning=False as Ollama's `think: false`.
        reasoning=False,
        num_ctx=LANGCHAIN_CONTEXT_SIZE,
        num_predict=LANGCHAIN_OUTPUT_TOKENS,
        keep_alive=OLLAMA_KEEP_ALIVE,
    )




