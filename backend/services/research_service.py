import asyncio
import time

from core.settings import MODEL_NAME


async def execute_research(question: str):
    from agents.langchain_agent import run_research
    start = time.perf_counter()

    report = await asyncio.to_thread(
        run_research,
        question
    )

    elapsed = time.perf_counter() - start

    return {
        "success": bool(report.strip()),
        "framework": "LangChain",
        "model": MODEL_NAME,
        "question": question,
        "report": report,
        "execution_time": round(elapsed, 2),
        "status": "completed" if report.strip() else "failed",
    }


async def execute_crewai_research(question: str):
    from agents.crewai_agent import run_crewai_research
    start = time.perf_counter()

    report = await asyncio.to_thread(
        run_crewai_research,
        question
    )

    elapsed = time.perf_counter() - start

    return {
        "success": bool(report.strip()),
        "framework": "CrewAI",
        "model": MODEL_NAME,
        "question": question,
        "report": report,
        "execution_time": round(elapsed, 2),
        "status": "completed" if report.strip() else "failed",
    }


async def execute_autogen_research(question: str):
    from agents.autogen_agent import run_autogen_research
    start = time.perf_counter()

    report = await asyncio.to_thread(
        run_autogen_research,
        question
    )

    elapsed = time.perf_counter() - start

    return {
        "success": bool(report.strip()),
        "framework": "AutoGen",
        "model": MODEL_NAME,
        "question": question,
        "report": report,
        "execution_time": round(elapsed, 2),
        "status": "completed" if report.strip() else "failed",
    }


async def execute_research_for_agent(agent: str, question: str, system_prompt: str):
    if agent == "langchain":
        from agents.langchain_agent import run_research
        runner = run_research
    elif agent == "crewai":
        from agents.crewai_agent import run_crewai_research
        runner = run_crewai_research
    elif agent == "autogen":
        from agents.autogen_agent import run_autogen_research
        runner = run_autogen_research
    else:
        runner = None
    if runner is None:
        raise ValueError(f"Unknown agent: {agent}")
    start = time.perf_counter()
    report = await asyncio.to_thread(runner, question, system_prompt)
    return {
        "success": bool(report.strip()), "framework": agent, "model": MODEL_NAME,
        "question": question, "report": report, "execution_time": round(time.perf_counter() - start, 2),
        "status": "completed" if report.strip() else "failed",
    }
