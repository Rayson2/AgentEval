import { useEffect, useState } from "react";
import {
  ArrowUpRight,
  BookOpen,
  Check,
  ChevronDown,
  Clock3,
  Copy,
  Edit3,
  FlaskConical,
  Layers3,
  LoaderCircle,
  Menu,
  Network,
  Search,
  Server,
  Sparkles,
  Trash2,
  Upload,
  X,
} from "lucide-react";

type FrameworkId = "langchain" | "crewai" | "autogen";

type Framework = {
  id: FrameworkId;
  name: string;
  caption: string;
  accent: string;
  icon: typeof Network;
  tools: string[];
};

type ResearchResponse = {
  success: boolean;
  framework: string;
  model: string;
  question: string;
  report: string;
  execution_time: number;
  status: string;
};

type Health = "checking" | "online" | "offline";

type ChatMessage = {
  id: string;
  role: "user" | "assistant";
  content: string;
  response?: ResearchResponse;
};

type PromptVersion = { id: string; agent: string; version: number; prompt: string; created_at: string; evaluation: { overall?: number }; benchmark: { quality?: number }; active: boolean; immutable: boolean; strategy: string; explanation: string };
type EvaluationResult = { id: string; dataset: string; status: string; created_at: string; summary?: Record<string, { statistics?: { mean?: number; success_rate?: number } }> };
type EvidenceDocument = { id: string; name: string; size: number; modified_at?: number };

const frameworks: Framework[] = [
  {
    id: "langchain",
    name: "LangChain",
    caption: "Document-grounded",
    accent: "sage",
    icon: Layers3,
    tools: ["Local documents"],
  },
  {
    id: "crewai",
    name: "CrewAI",
    caption: "Web research crew",
    accent: "coral",
    icon: Network,
    tools: ["Serper web"],
  },
  {
    id: "autogen",
    name: "AutoGen",
    caption: "Adaptive researcher",
    accent: "blue",
    icon: FlaskConical,
    tools: ["Local documents", "Serper web"],
  },
];

const starterQuestions = [
  "What are the main security challenges in federated learning?",
  "Compare symbolic AI with modern neural approaches.",
  "What research gaps exist in privacy-preserving machine learning?",
];

function App() {
  const [framework, setFramework] = useState<FrameworkId>("autogen");
  const [question, setQuestion] = useState("");
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [isRunning, setIsRunning] = useState(false);
  const [error, setError] = useState("");
  const [health, setHealth] = useState<Health>("checking");
  const [copied, setCopied] = useState(false);
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [view, setView] = useState<"research" | "prompts" | "evaluation" | "library">("research");
  const [promptText, setPromptText] = useState("");
  const [promptVersions, setPromptVersions] = useState<PromptVersion[]>([]);
  const [promptAnalysis, setPromptAnalysis] = useState<any>(null);
  const [promptBusy, setPromptBusy] = useState(false);
  const [promptNotice, setPromptNotice] = useState("");
  const [evaluations, setEvaluations] = useState<EvaluationResult[]>([]);
  const [evaluationBusy, setEvaluationBusy] = useState(false);
  const [evaluationNotice, setEvaluationNotice] = useState("");
  const [selectedEvaluation, setSelectedEvaluation] = useState<any>(null);
  const [documents, setDocuments] = useState<EvidenceDocument[]>([]);
  const [documentBusy, setDocumentBusy] = useState(false);
  const [documentNotice, setDocumentNotice] = useState("");

  const selected = frameworks.find((item) => item.id === framework)!;
  const SelectedIcon = selected.icon;

  useEffect(() => {
    fetch("/api/health")
      .then((result) => {
        if (!result.ok) throw new Error("offline");
        setHealth("online");
      })
      .catch(() => setHealth("offline"));
  }, []);

  useEffect(() => {
    if (view !== "prompts") return;
    fetch(`/api/prompts/${framework}/versions`).then((response) => response.json()).then((data) => {
      const versions = (data.versions || []) as PromptVersion[];
      setPromptVersions(versions);
      const active = versions.find((item) => item.active) || versions[0];
      if (active) setPromptText(active.prompt);
    }).catch(() => setPromptNotice("Prompt service is unavailable."));
  }, [view, framework]);

  useEffect(() => {
    if (view !== "evaluation") return;
    fetch("/api/evaluation/results").then((response) => response.json()).then((data) => setEvaluations(data.results || [])).catch(() => setEvaluationNotice("Evaluation service is unavailable."));
  }, [view]);

  useEffect(() => {
    if (view !== "library") return;
    fetch("/api/documents").then((response) => response.json()).then((data) => setDocuments(data.documents || [])).catch(() => setDocumentNotice("Evidence library is unavailable."));
  }, [view]);

  async function uploadDocument(file: File) {
    setDocumentBusy(true); setDocumentNotice("");
    try { const form = new FormData(); form.append("file", file); const response = await fetch("/api/documents", { method: "POST", body: form }); const data = await response.json(); if (!response.ok) throw new Error(data.detail); setDocuments((current) => [...current, data]); setDocumentNotice(`${file.name} added to the evidence library.`); }
    catch (error) { setDocumentNotice(error instanceof Error ? error.message : "Upload failed."); } finally { setDocumentBusy(false); }
  }

  async function deleteDocument(id: string) {
    if (!window.confirm(`Delete ${id}?`)) return;
    setDocumentBusy(true);
    try { const response = await fetch(`/api/documents/${encodeURIComponent(id)}`, { method: "DELETE" }); const data = await response.json(); if (!response.ok) throw new Error(data.detail); setDocuments((current) => current.filter((item) => item.id !== id)); setDocumentNotice("Document deleted."); }
    catch (error) { setDocumentNotice(error instanceof Error ? error.message : "Delete failed."); } finally { setDocumentBusy(false); }
  }

  async function runEvaluation() {
    setEvaluationBusy(true); setEvaluationNotice("");
    try { const response = await fetch("/api/evaluation/run", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ dataset: "academic_research_v1", agents: frameworks.map((item) => item.id), runs_per_question: 1 }) }); const data = await response.json(); if (!response.ok) throw new Error(data.detail); setEvaluations((current) => [data, ...current]); setEvaluationNotice(`Evaluation ${data.id} completed.`); }
    catch (error) { setEvaluationNotice(error instanceof Error ? error.message : "Evaluation failed."); } finally { setEvaluationBusy(false); }
  }

  async function openEvaluation(id: string) {
    try { const response = await fetch(`/api/evaluation/results/${id}`); if (!response.ok) throw new Error("Unable to load evaluation"); setSelectedEvaluation(await response.json()); }
    catch (error) { setEvaluationNotice(error instanceof Error ? error.message : "Unable to load evaluation."); }
  }

  async function analyzePrompt() {
    setPromptBusy(true); setPromptNotice("");
    try { const response = await fetch(`/api/prompts/${framework}/analyze`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ prompt: promptText }) }); setPromptAnalysis(await response.json()); }
    catch { setPromptNotice("Analysis failed. Check the backend."); } finally { setPromptBusy(false); }
  }

  async function optimizePrompt() {
    setPromptBusy(true); setPromptNotice("");
    try { const response = await fetch(`/api/prompts/${framework}/optimize`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ prompt: promptText, strategy: "evidence-based clarity and hallucination reduction" }) }); const data = await response.json(); if (!response.ok) throw new Error(data.detail); setPromptText(data.version.prompt); setPromptNotice(`Draft v${data.version.version} created. Benchmark it before activation.`); const versions = await fetch(`/api/prompts/${framework}/versions`).then((item) => item.json()); setPromptVersions(versions.versions || []); }
    catch (error) { setPromptNotice(error instanceof Error ? error.message : "Optimization failed."); } finally { setPromptBusy(false); }
  }

  async function activateVersion(versionId: string) {
    setPromptBusy(true);
    try { const response = await fetch(`/api/prompts/${framework}/activate/${versionId}`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ automatic: false }) }); if (!response.ok) throw new Error("Activation failed"); setPromptNotice("Version activated."); const versions = await fetch(`/api/prompts/${framework}/versions`).then((item) => item.json()); setPromptVersions(versions.versions || []); }
    catch (error) { setPromptNotice(error instanceof Error ? error.message : "Activation failed."); } finally { setPromptBusy(false); }
  }

  async function runResearch() {
    if (question.trim().length < 10 || isRunning) return;

    setIsRunning(true);
    setError("");
    const submittedQuestion = question.trim();
    setMessages((current) => [...current, { id: `${Date.now()}-user`, role: "user", content: submittedQuestion }]);
    setQuestion("");

    try {
      const result = await fetch(`/api/research/${framework}`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question: submittedQuestion }),
      });

      const payload = (await result.json()) as ResearchResponse | { detail?: string };
      if (!result.ok) throw new Error("detail" in payload ? payload.detail : "Research request failed.");
      const completedResponse = payload as ResearchResponse;
      setMessages((current) => [...current, { id: `${Date.now()}-assistant`, role: "assistant", content: completedResponse.report, response: completedResponse }]);
    } catch (requestError) {
      setError(requestError instanceof Error ? requestError.message : "Unable to reach the research API.");
    } finally {
      setIsRunning(false);
    }
  }

  async function copyReport(report: string) {
    await navigator.clipboard.writeText(report);
    setCopied(true);
    window.setTimeout(() => setCopied(false), 1800);
  }

  return (
    <div className="app-shell">
      <aside className={`sidebar ${sidebarOpen ? "sidebar-open" : ""}`}>
        <div className="brand-row">
          <div className="brand-mark"><Sparkles size={17} strokeWidth={2.5} /></div>
          <div>
            <div className="brand-name">AGENTEVAL</div>
            <div className="brand-subtitle">Research console</div>
          </div>
          <button className="icon-button mobile-close" onClick={() => setSidebarOpen(false)} aria-label="Close navigation"><X size={18} /></button>
        </div>

        <div className="sidebar-section">
          <div className="eyebrow">Workspace</div>
          <button className={`nav-item ${view === "research" ? "nav-item-active" : ""}`} onClick={() => setView("research")}><Search size={16} /> Research desk {view === "research" && <span className="nav-pulse" />}</button>
          <button className={`nav-item ${view === "prompts" ? "nav-item-active" : "nav-item-muted"}`} onClick={() => setView("prompts")}><Edit3 size={16} /> System Prompt Optimizer {view === "prompts" && <span className="nav-pulse" />}</button>
          <button className={`nav-item ${view === "evaluation" ? "nav-item-active" : "nav-item-muted"}`} onClick={() => setView("evaluation")}><FlaskConical size={16} /> Agent Evaluation {view === "evaluation" && <span className="nav-pulse" />}</button>
          <button className={`nav-item ${view === "library" ? "nav-item-active" : "nav-item-muted"}`} onClick={() => setView("library")}><BookOpen size={16} /> Evidence library {view === "library" && <span className="nav-pulse" />}</button>
        </div>

        <div className="sidebar-footer">
          <div className={`health-row ${health}`}><span className="health-dot" /><span>Ollama {health === "checking" ? "checking" : health === "online" ? "connected" : "unavailable"}</span></div>
          <div className="model-row"><Server size={14} /> qwen3:1.7b</div>
        </div>
      </aside>

      {sidebarOpen && <button className="sidebar-scrim" onClick={() => setSidebarOpen(false)} aria-label="Close navigation" />}

      <main className="main-content">
        <header className="topbar">
          <button className="icon-button mobile-menu" onClick={() => setSidebarOpen(true)} aria-label="Open navigation"><Menu size={20} /></button>
          <div className="crumb"><span>Workspace</span><ChevronDown size={14} /><strong>{view === "research" ? "Research desk" : view === "prompts" ? "System Prompt Optimizer" : view === "evaluation" ? "Agent Evaluation" : "Evidence library"}</strong></div>
          <div className="topbar-right"><span className="live-label"><span className="live-dot" /> Local session</span><button className="avatar" aria-label="Profile">R</button></div>
        </header>

        <div className="content-wrap">
          {view === "library" && <section className="optimizer-view"><section className="chat-header"><div><p className="kicker">Local research sources</p><h1>Evidence <em>library.</em></h1></div><label className="run-button upload-button"><Upload size={15} /> Add document<input type="file" accept=".md,.txt,text/markdown,text/plain" disabled={documentBusy} onChange={(event) => { const file = event.target.files?.[0]; if (file) void uploadDocument(file); event.currentTarget.value = ""; }} /></label></section>{documentNotice && <div className="prompt-notice">{documentNotice}</div>}<section className="versions-card"><div className="section-heading-light"><div><div className="panel-label">Available evidence</div><h2>Documents</h2></div><span className="eyebrow">{documents.length} files</span></div>{documents.length ? documents.map((document) => <div className="document-row" key={document.id}><div><strong>{document.name}</strong><span>{Math.round(document.size / 1024) || 1} KB · local document</span></div><button className="delete-document" onClick={() => void deleteDocument(document.id)} disabled={documentBusy} aria-label={`Delete ${document.name}`}><Trash2 size={15} /></button></div>) : <p className="empty-copy">No evidence files yet. Add a Markdown or text document to make it available to local-document agents.</p>}</section></section>}
          {view === "prompts" && <section className="optimizer-view"><section className="chat-header"><div><p className="kicker">Agent instructions / {selected.name}</p><h1>Prompt <em>optimizer.</em></h1></div><div className="session-caption"><span className="live-dot" /> Baseline protected</div></section><div className="optimizer-grid"><section className="prompt-editor composer-panel"><div className="composer-meta"><span className="panel-label">Active system prompt</span><span className="char-count">{promptText.length} chars</span></div><textarea value={promptText} onChange={(event) => setPromptText(event.target.value)} /><div className="optimizer-actions"><button className="secondary-button" onClick={() => void analyzePrompt()} disabled={promptBusy}><Search size={14} /> Analyze</button><button className="run-button" onClick={() => void optimizePrompt()} disabled={promptBusy}><Sparkles size={15} /> Optimize</button></div></section><section className="analysis-card"><div className="panel-label">Quality assessment</div>{promptAnalysis ? <><div className="quality-score">{promptAnalysis.evaluation?.overall ?? 0}<small>/100</small></div><p><strong>Strengths</strong><br />{(promptAnalysis.evaluation?.strengths || []).join(" · ") || "None identified"}</p><p><strong>Weaknesses</strong><br />{(promptAnalysis.evaluation?.weaknesses || []).join(" · ") || "None identified"}</p></> : <p>Analyze the current prompt to see scored dimensions and weaknesses.</p>}</section></div>{promptNotice && <div className="prompt-notice">{promptNotice}</div>}<section className="versions-card"><div className="section-heading-light"><div><div className="panel-label">Prompt history</div><h2>Versions</h2></div><span className="eyebrow">{promptVersions.length} saved</span></div>{promptVersions.slice().reverse().map((version) => <div className="version-row" key={version.id}><div><strong>v{version.version}</strong><span>{new Date(version.created_at).toLocaleDateString()}</span><small>{version.strategy}</small></div><div className="version-metrics"><span>Score {version.evaluation?.overall ?? "—"}</span><span>{version.benchmark?.quality ? `Benchmark ${version.benchmark.quality}` : "Not benchmarked"}</span>{version.active ? <b>Active</b> : <button onClick={() => void activateVersion(version.id)}>Activate</button>}</div></div>)}</section></section>}
          {view === "evaluation" && <section className="optimizer-view"><section className="chat-header"><div><p className="kicker">Reproducible benchmark workspace</p><h1>Agent <em>evaluation.</em></h1></div><button className="run-button" onClick={() => void runEvaluation()} disabled={evaluationBusy}>{evaluationBusy ? "Running…" : "Run benchmark"}</button></section>{evaluationNotice && <div className="prompt-notice">{evaluationNotice}</div>}<div className="evaluation-summary"><div><span>Experiments</span><strong>{evaluations.length}</strong></div><div><span>Dataset</span><strong>academic_research_v1</strong></div><div><span>Agents</span><strong>03</strong></div><div><span>Scoring</span><strong>Null-aware</strong></div></div><section className="method-card"><div className="panel-label">How evaluation works</div><p>Every selected agent receives the same dataset question and prompt version. Each report is recorded, deterministic checks are calculated, and available metrics are combined with a weighted mean. Missing evidence-dependent metrics stay <code>null</code>; they are not treated as failures or zeros.</p><div className="method-steps"><span>01 · Execute</span><span>02 · Judge</span><span>03 · Score</span><span>04 · Persist</span></div></section><section className="versions-card"><div className="section-heading-light"><div><div className="panel-label">History</div><h2>Experiments</h2></div></div>{evaluations.length ? evaluations.map((item) => <button className="experiment-row" key={item.id} onClick={() => void openEvaluation(item.id)}><div><strong>{item.id}</strong><span>{new Date(item.created_at).toLocaleString()}</span><small>{item.dataset} · {item.status}</small></div><div className="version-metrics">{Object.entries(item.summary || {}).map(([agent, summary]) => <span key={agent}>{agent}: {summary.statistics?.mean ?? "—"}</span>)}<ArrowUpRight size={14} /></div></button>) : <p className="empty-copy">No evaluations yet. Run the default benchmark to create a reproducible experiment.</p>}</section>{selectedEvaluation && <section className="versions-card evaluation-detail"><div className="section-heading-light"><div><div className="panel-label">Saved evaluation</div><h2>{selectedEvaluation.id}</h2></div><span className="eyebrow">{selectedEvaluation.status}</span></div><p className="detail-method">Scoring methodology: weighted arithmetic mean over available 0–100 metrics with weight renormalization for missing values.</p>{(selectedEvaluation.runs || []).map((run: any) => { const result = JSON.parse(run.result); return <div className="run-detail" key={run.id}><div><strong>{run.agent}</strong><span>{run.question_id || "question"} · {result.status}</span></div><div className="version-metrics"><span>Score {result.metrics?.overall ?? "—"}</span><span>{run.execution_time?.toFixed?.(2) || run.execution_time}s</span></div>{result.error && <small className="failure-text">Failure saved: {result.error}</small>}</div>; })}</section>}</section>}
          {view === "research" && <>
          <section className="chat-header"><div><p className="kicker">Open-ended inquiry / {String(messages.filter((message) => message.role === "user").length + 1).padStart(2, "0")}</p><h1>Research <em>together.</em></h1></div><div className="session-caption"><span className="live-dot" /> Threaded session</div></section>

          <section className={`chat-thread ${messages.length || isRunning || error ? "chat-active" : ""}`}>
            {!messages.length && !isRunning && !error && <div className="chat-welcome"><div className="empty-icon"><Sparkles size={21} /></div><h2>What are you curious about?</h2><p>Ask a question and your selected agent will investigate it with the tools available in this workspace.</p></div>}
            {messages.map((message) => message.role === "user" ? <div className="message-row user-row" key={message.id}><div className="message-bubble user-bubble">{message.content}</div><div className="message-avatar user-avatar">R</div></div> : <div className="message-row assistant-row" key={message.id}><div className={`message-avatar assistant-avatar ${selected.accent}`}><Sparkles size={15} /></div><div className="assistant-column"><div className="message-label"><strong>{message.response?.framework || selected.name}</strong><span>researcher</span></div><div className="message-bubble assistant-bubble"><div className="report-body">{message.content.split("\n").map((paragraph, index) => paragraph.trim() ? <p key={`${paragraph}-${index}`}>{paragraph}</p> : <div className="report-gap" key={`gap-${index}`} />)}</div></div>{message.response && <div className="message-meta"><span><Clock3 size={13} /> {message.response.execution_time.toFixed(2)}s</span><span><SelectedIcon size={13} /> {message.response.model}</span><button onClick={() => copyReport(message.content)}>{copied ? <Check size={13} /> : <Copy size={13} />} {copied ? "Copied" : "Copy"}</button></div>}</div></div>)}
            {isRunning && <div className="message-row assistant-row"><div className={`message-avatar assistant-avatar ${selected.accent}`}><Sparkles size={15} /></div><div className="assistant-column"><div className="message-label"><strong>{selected.name}</strong><span>researcher</span></div><div className="typing-bubble"><span /><span /><span /></div></div></div>}
            {error && <div className="error-state"><div className="error-icon">!</div><div><strong>Research could not be completed</strong><p>{error}. Check that the backend and Ollama are running.</p></div></div>}
          </section>

          {!messages.length && <div className="suggestions"><span>Try a direction</span>{starterQuestions.map((item) => <button key={item} onClick={() => setQuestion(item)}>{item}</button>)}</div>}

          <section className="composer-panel chat-composer">
            <div className="composer-meta"><span className="panel-label">Message research agent</span><span className="char-count">{question.length} / 2,000</span></div>
            <textarea value={question} onChange={(event) => setQuestion(event.target.value)} onKeyDown={(event) => { if (event.key === "Enter" && !event.shiftKey) { event.preventDefault(); void runResearch(); } }} placeholder="Ask a follow-up or start a new investigation..." maxLength={2000} />
            <div className="composer-footer"><div className="agent-picker"><div className="selected-framework"><span className={`framework-icon small ${selected.accent}`}><SelectedIcon size={15} /></span><select className="agent-select" value={framework} onChange={(event) => setFramework(event.target.value as FrameworkId)} aria-label="Choose research agent">{frameworks.map((item) => <option key={item.id} value={item.id}>{item.name} · {item.tools.join(" + ")}</option>)}</select><ChevronDown size={14} /></div><div className="agent-picker-hint">Change research agent</div></div><button className="run-button" onClick={runResearch} disabled={isRunning || question.trim().length < 10}>{isRunning ? <><LoaderCircle className="spin" size={17} /> Thinking</> : <>Send <ArrowUpRight size={17} /></>}</button></div>
          </section></>}
        </div>
        <footer className="page-footer"><span>AGENT / LAB</span><span>Local inference · Evidence-aware research</span></footer>
      </main>
    </div>
  );
}

export default App;
