import asyncio
import time
from typing import Any

try:
    from autogen_agentchat.agents import AssistantAgent
    from autogen_ext.models.ollama import OllamaChatCompletionClient
except ModuleNotFoundError:  # Optional framework dependency; fail only when invoked.
    AssistantAgent = None
    OllamaChatCompletionClient = None
from dotenv import load_dotenv

from core.settings import (
    CONTEXT_WINDOW_SIZE,
    LLM_TEMPERATURE,
    MAX_OUTPUT_TOKENS,
    MODEL_NAME,
    OLLAMA_URL,
)
from tools.research_tools import read_document, search_documents
from tools.websearch_tool import WebSearchSession
from prompt_optimizer.prompt_configs import PROMPT_CONFIGS

load_dotenv()

SYSTEM_MESSAGE = PROMPT_CONFIGS["autogen"].prompt


def _search_documents(query: str) -> str:
    """Search the local research documents."""
    return str(search_documents.invoke({"query": query}))


def _read_document(document_id: str) -> str:
    """Read a local research document by its document ID."""
    return str(read_document.invoke({"document_id": document_id}))


def _extract_text(message: Any) -> str:
    content = getattr(message, "content", "")

    if isinstance(content, str):
        return content.strip()

    if isinstance(content, list):
        parts = []
        for item in content:
            if isinstance(item, str):
                parts.append(item)
            elif isinstance(item, dict) and item.get("text"):
                parts.append(item["text"])
        return "\n".join(parts).strip()

    return ""


async def _run_autogen_research(question: str, system_prompt: str = SYSTEM_MESSAGE) -> str:
    if AssistantAgent is None or OllamaChatCompletionClient is None:
        raise RuntimeError("AutoGen dependencies are not installed. Install autogen-agentchat and autogen-ext[ollama].")
    search_session = WebSearchSession()
    model_client = OllamaChatCompletionClient(
        model=MODEL_NAME,
        host=OLLAMA_URL,
        model_info={
            "vision": False,
            "function_calling": True,
            "json_output": False,
            "family": "unknown",
        },
        options={
            "temperature": LLM_TEMPERATURE,
            "num_predict": MAX_OUTPUT_TOKENS,
            "num_ctx": CONTEXT_WINDOW_SIZE,
            # Ollama's native chat option: disable Qwen thinking for every turn.
            "think": False,
        },
    )

    agent = AssistantAgent(
        name="autogen_researcher",
        model_client=model_client,
        tools=[
            _search_documents,
            _read_document,
            search_session.search,
        ],
        system_message=system_prompt,
        max_tool_iterations=3,
        reflect_on_tool_use=True,
    )

    try:
        result = await agent.run(task=question)
        for message in reversed(result.messages):
            report = _extract_text(message)
            if report:
                return report
        return "The AutoGen agent returned an empty response."
    finally:
        await model_client.close()


def run_autogen_research(question: str, system_prompt: str = SYSTEM_MESSAGE) -> str:
    """Run research with AutoGen and both local and web search tools."""
    start_time = time.perf_counter()
    print("[1/3] Initializing AutoGen research agent...", flush=True)
    print("[2/3] AutoGen agent has document and web search tools.", flush=True)

    report = asyncio.run(_run_autogen_research(question, system_prompt))

    print(
        f"[3/3] AutoGen execution time: "
        f"{time.perf_counter() - start_time:.2f}s",
        flush=True,
    )
    return report
