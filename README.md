  # Agent Research API

  A local academic research assistant built with **FastAPI, LangChain, CrewAI, AutoGen, and Ollama**. The project evaluates agent frameworks on open-ended research questions without a single ground-truth answer.

  It uses the locally hosted `qwen3:1.7b` model through Ollama. LangChain uses local research documents, while CrewAI and AutoGen can use local documents and bounded Serper-powered web search.

  ## Features

  - Local LLM inference using Ollama.
  - FastAPI backend with REST API endpoints.
  - LangChain-based research using local documents.
  - CrewAI integration for web-based research using Serper.
  - AutoGen integration with local document and web-search tools.
  - Execution-time measurement for framework evaluation.
  - Interactive API documentation through Swagger UI.

  ## Frameworks

  | Framework | Research sources | Endpoint |
  | --- | --- | --- |
  | LangChain | Local documents | `/api/research/langchain` |
  | CrewAI | Serper web search | `/api/research/crewai` |
  | AutoGen | Local documents and Serper web search | `/api/research/autogen` |

  ## Requirements

  - Python 3.11 (recommended)
  - [uv](https://docs.astral.sh/uv/)
  - [Ollama](https://ollama.com/)
  - `qwen3:1.7b` Ollama model
  - [Bun](https://bun.sh/) or another npm-compatible package manager
  - Serper API key for CrewAI and AutoGen web search

  > **Note:** Use Python 3.11 for CrewAI compatibility. Python 3.14 is not currently supported by the CrewAI installation requirements.

  ## Setup

  ### 1. Install and start Ollama

  Install Ollama, start its service, and download the model:

  ```bash
  ollama pull qwen3:1.7b
  ```

  Verify that the model is available:

  ```bash
  ollama list
  ```

  ### 2. Create the Python environment

  From the repository root:

  ```bash
  uv python install 3.11
  uv venv --python 3.11 .venv
  source .venv/bin/activate
  ```

  Verify the Python version:

  ```bash
  python --version
  ```

  ### 3. Install backend dependencies

  ```bash
  uv pip install --upgrade pip
  uv pip install -r backend/requirements.txt
  ```

  ### 4. Install CrewAI dependencies

  Install CrewAI library inside the activated virtual environment:

  ```bash
  uv pip install crewai crewai-tools
  ```

  Verify the installation:

  ```bash
  python -c "import crewai; print('CrewAI:', crewai.__version__)"
  python -c "from crewai_tools import SerperDevTool; print('Serper: OK')"
  python -c "from crewai import LLM; print('LLM integration: OK')"
  ```

  AutoGen dependencies are installed from `backend/requirements.txt`. Verify the
  installation with:

  ```bash
  python -c "from autogen_agentchat.agents import AssistantAgent; print('AutoGen: OK')"
  python -c "from autogen_ext.models.ollama import OllamaChatCompletionClient; print('AutoGen Ollama: OK')"
  ```

  ### 5. Configure Serper API

  Create a `.env` file inside the `backend/` directory:

  ```env
  MODEL_NAME=qwen3:1.7b
  OLLAMA_URL=http://localhost:11434
  LLM_TEMPERATURE=0.2
  MAX_OUTPUT_TOKENS=1600
  CONTEXT_WINDOW_SIZE=8192
  LANGCHAIN_CONTEXT_SIZE=2048
  LANGCHAIN_OUTPUT_TOKENS=250
  OLLAMA_KEEP_ALIVE=5m
  MAX_SEARCH_CALLS=2
  SERPER_RESULTS=2
  SERPER_COUNTRY=in
  SERPER_LOCALE=en-IN
  SERPER_API_KEY=your_serper_api_key
  ```

  Replace the placeholder with your actual API key.

  All model, Ollama, generation, and web-search settings are read from this
  file. The backend provides the same values as defaults when a setting is not
  defined.

  Do not commit `.env` or expose your API key in source code. Ensure it is included in `.gitignore`.

  If you only plan to use LangChain with the bundled documents, a Serper key is
  not required. CrewAI and AutoGen need `SERPER_API_KEY` when their web-search
  tools are used.

  ### 6. Start the API

  ```bash
  cd backend
  uvicorn main:app --reload
  ```

  The API is available at:

  - API: http://localhost:8000
  - Swagger documentation: http://localhost:8000/docs

  ### 7. Start the React frontend

  In a second terminal, install the frontend dependencies and start Vite:

  ```bash
  cd frontend
  bun install
  bun run dev
  ```

  The research console is available at http://localhost:5173. During development,
  Vite proxies `/api` requests to the FastAPI server at `http://localhost:8000`.

  ## API

  ### Health check

  ```bash
  curl http://localhost:8000/api/health
  ```

  Checks whether the API can connect to Ollama.

  ### Run research

  The API exposes one endpoint for each framework:

  ```http
  POST /api/research/langchain
  POST /api/research/crewai
  POST /api/research/autogen
  ```

  The `question` must contain between 10 and 2,000 characters.

  The response includes:

  - Generated research report
  - Framework name
  - Model name
  - Execution time
  - Completion status

  ## Project Structure

  ```text
  agenteval/
  ├── backend/
  │   ├── agents/
  │   │   ├── langchain_agent.py
  │   │   ├── crewai_agent.py
  │   │   └── autogen_agent.py
  │   ├── core/
  │   │   └── ollama_client.py
  │   ├── datasets/
  │   │   └── documents/
  │   ├── schemas/
  │   │   └── research.py
  │   ├── services/
  │   │   └── research_service.py
  │   ├── tools/
  │   │   ├── research_tools.py
  │   │   └── websearch_tool.py
  │   ├── .env
  │   ├── requirements.txt
  │   └── main.py
  ├── frontend/
  │   ├── src/
  │   │   ├── App.tsx
  │   │   └── styles.css
  │   ├── package.json
  │   └── vite.config.ts
  └── README.md
  ```

  ## Development

  Always activate the virtual environment before running the backend:

  ```bash
  source .venv/bin/activate
  ```

  Run the API from the backend directory:

  ```bash
  cd backend
  uvicorn main:app --reload
  ```

  Build the frontend for production with:

  ```bash
  cd frontend
  bun run build
  ```

  Run the backend checks from the repository root with the virtual environment
  active:

  ```bash
  python -m compileall backend
  ```

  The files in `backend/test/` are framework-specific smoke tests. Run an
  individual test from the repository root when its required services and API
  keys are available, for example:

  ```bash
  python backend/test/langchain_test.py
  ```


  ## Evaluation Considerations

  The project compares agent frameworks on open-ended research tasks.

  Important evaluation metrics include:

  - **Response quality:** Relevance, completeness, and factual accuracy.
  - **Execution time:** Total time required to generate the report.
  - **Tool usage:** Effectiveness of document retrieval and web search.
  - **Source quality:** Credibility and relevance of supporting information.
  - **Consistency:** Stability across repeated research questions.

  For a fair comparison, use equivalent research questions, model settings, output limits, and retrieval capabilities. Local-document retrieval and web search should be evaluated separately or made equivalent across frameworks.

  ## Development Notes

  ### System Prompt Optimizer

  The API includes an integrated, framework-specific system prompt optimizer. It
  changes agent instructions only; it does not fine-tune or modify the Ollama
  `qwen3:1.7b` model.

  Each framework has an immutable baseline and independently managed prompt
  versions. The optimizer analyzes prompt quality, generates a draft with the
  existing Ollama client, validates security boundaries, runs repeatable research
  benchmarks, and records the result. Drafts are never activated automatically by
  the optimization endpoint. Manual activation and threshold-gated automatic
  activation are separate operations.

  Useful endpoints:

  ```text
  POST /api/prompts/{agent}/analyze
  POST /api/prompts/{agent}/optimize
  POST /api/prompts/{agent}/benchmark
  GET  /api/prompts/{agent}/versions
  GET  /api/prompts/{agent}/versions/{version_id}
  GET  /api/prompts/{agent}/compare
  GET  /api/prompts/{agent}/active
  POST /api/prompts/{agent}/activate/{version_id}
  POST /api/prompts/{agent}/rollback/{version_id}
  ```

  Use the same `questions` and `runs_per_question` in benchmark requests for
  before/after comparisons. A benchmark records research quality, factual/source
  quality proxies, reliability, task completion, execution time, and output token
  count. The comparison engine handles zero baselines safely and does not treat a
  single LLM-judge result as sufficient evidence. Prompt records are stored in
  `backend/data/prompt_versions.json`; keep this file with the project so prompt
  history and the stable baselines survive restarts.

### Agent Evaluation

The Agent Evaluation section adds reproducible benchmarking for the three
research frameworks. The default `academic_research_v1` dataset contains
factual and open-ended research questions and can be extended through the API.
Evaluation runs use identical dataset questions and configurable repetitions,
record every execution in SQLite, retain failures and timeouts, and report
null when a metric cannot be established from available evidence. Scores use a
configurable weighted mean over available 0–100 metrics; missing metrics are
excluded and the remaining weights are renormalized.

Evaluation endpoints include:

```text
POST /api/evaluation/run
POST /api/evaluation/benchmark
POST /api/evaluation/cancel/{evaluation_id}
GET  /api/evaluation/results
GET  /api/evaluation/results/{evaluation_id}
GET  /api/evaluation/compare?evaluation_id=...
GET  /api/evaluation/rankings
GET  /api/evaluation/metrics
GET/POST /api/evaluation/datasets
GET/PUT/DELETE /api/evaluation/datasets/{dataset_id}
POST /api/evaluation/results/{evaluation_id}/review
```

History is stored in `backend/data/evaluations.db`. Configure it and the
evaluation defaults with `EVALUATION_DATABASE_URL`, `EVALUATION_DEFAULT_RUNS`,
`EVALUATION_TIMEOUT`, `EVALUATION_JUDGE_MODEL`, and
`EVALUATION_JUDGE_TEMPERATURE`. The React Agent Evaluation page starts a
three-framework benchmark and displays experiment history. Research capability
differences are preserved in each run's framework and source configuration;
cross-framework results should not be interpreted as perfectly controlled when
the available tools differ.

### Evidence Library

The Research desk selects the active agent directly from the composer. The
sidebar no longer duplicates the framework list. Evidence files can be managed
from the frontend or through these endpoints:

```text
GET    /api/documents
POST   /api/documents       # multipart field: file (.md or .txt)
DELETE /api/documents/{id}
```

Uploaded documents are stored in `backend/datasets/documents` and are available
to local-document tools immediately. File names are sanitized, path traversal
is rejected, and unsupported formats are refused.

  - Ollama runs locally at `http://localhost:11434`.
  - The default model is `qwen3:1.7b`.
  - Keep the model and generation settings consistent across framework evaluations.
  - The API currently uses permissive CORS settings for local development.
  - Configure `allow_origins` in `backend/main.py` before deployment outside a trusted local environment.
  - Do not expose the local API or Ollama service publicly without appropriate security controls.

  ## Troubleshooting

  - **Ollama is disconnected:** confirm that Ollama is running and that
    `ollama list` contains `qwen3:1.7b`.
  - **The frontend cannot reach the API:** start Uvicorn on port `8000` and
    Vite on port `5173`. The Vite development server proxies `/api` requests to
    the backend.
  - **Web research fails:** check `SERPER_API_KEY` in `backend/.env` and verify
    that the key has access to the Serper API.
  - **Dependency installation fails:** use Python 3.11 for CrewAI compatibility
    and install CrewAI separately as shown in the setup steps.
- **AutoGen dependencies are not installed:** install the pinned AutoGen
  packages from `backend/requirements.txt`. The project requires the real
  `0.7.5` releases; the unrelated `0.0.x` placeholder packages do not provide
  the AutoGen Ollama client. If an existing CrewAI environment reports a
  protobuf conflict, keep the CrewAI-compatible protobuf runtime installed and
  restart Uvicorn before retrying the AutoGen endpoint.
