# AI Agents with Python 2027: RAG, Tools & Evaluation — 2027 Curriculum

**Course:** AI Agents with Python 2027: RAG, Tools & Evaluation
**Instructor:** Emmanuel Corels (Emmanuel Corels Academy)
**Format:** 10 stages, 48 hands-on lessons, plus a Course Introduction built last
**Project thread:** one inspectable IT Help-Desk & Operations Agent, built on synthetic documents (outdated guidance, conflicting procedures, restricted notes)

Every lesson is a multi-minute, unhurried lecture: it explains why the engineering problem exists, how the naive approach fails, and how the production code works line by line (Academy standards #67 and #68). Every hands-on lesson ships copy-pasteable commands in [COMMANDS_AND_EXPLANATIONS.md](COMMANDS_AND_EXPLANATIONS.md).

**Toolchain (provider-agnostic):** Python 3.13–3.15 with `uv`, Pydantic v2, local Ollama plus deterministic offline mocks, PydanticAI 2.x, LangGraph 1.3.x, MCP (Model Context Protocol), hybrid retrieval (BM25 + dense vectors + Reciprocal Rank Fusion + reranking), DeepEval, Promptfoo, OpenTelemetry GenAI tracing, FastAPI. Every lab runs offline with mocks; live model exercises are optional and need authorized API access.

Legacy folders (`modules/`, `offline_lab/`, `ingestion_lab/`) are kept intact.

---

## Stage 1: Agent Architecture, Environment & Trust Boundaries (Lessons 1–4)

| # | Lesson | What you build |
|---:|---|---|
| 1 | RAG vs. Workflows vs. Autonomous Agents (Choosing the Right Architecture) | Side-by-side lab: naive single-prompt LLM, deterministic RAG workflow, bounded tool-calling agent loop on stale, conflicting and restricted help-desk documents |
| 2 | Modern Python AI Workspace Setup (`uv`, Python 3.13–3.15, `pytest`, Local Ollama & Provider-Agnostic Config) | Reproducible project with locked dependencies, test runner and a provider switch |
| 3 | Designing the Help-Desk Agent Blueprint, Acceptance Contract & Failure Budget | Written acceptance contract with measurable pass/fail criteria |
| 4 | Mapping Trust Boundaries: Untrusted Users, Untrusted Docs, Tool Permissions & Data Classification | Trust-boundary map and data-classification table for the agent |

## Stage 2: Model APIs, Structured Outputs & Application Contracts (Lessons 5–8)

| # | Lesson | What you build |
|---:|---|---|
| 5 | Provider-Agnostic Model Clients, Timeouts, Bounded Retries & Version Pinning | One client interface over Ollama, cloud APIs and mocks |
| 6 | Deterministic Mock Clients & Replay Fixtures for Fast, Zero-Cost `pytest` Runs | Recorded fixtures and replay client for CI |
| 7 | Strict Structured Outputs with Pydantic v2: Designing Answer, Citation & Ticket Schemas | Validated answer, citation and ticket models |
| 8 | Handling Refusals, Truncation, Validation Retries & Separating Valid JSON from True Content | Retry-on-validation loop that rejects well-formed but wrong output |

## Stage 3: Document Governance, Ingestion & Chunking (Lessons 9–12)

| # | Lesson | What you build |
|---:|---|---|
| 9 | Corpus Governance: Inventorying Messy Docs, Stale Policies, Conflicts & Access-Control Metadata | Corpus inventory with status, effective date and access labels |
| 10 | Clean Extraction from PDF, Markdown, HTML & Tables While Preserving Headings & Provenance | Extractors that keep heading paths and source locations |
| 11 | Structure-Aware & Contextual Chunking: Preventing Split-Policy & Lost-Header Failures | Chunker that keeps rules whole and prepends context |
| 12 | Milestone 1 — Building a Verified Corpus Manifest & Reproducible Ingestion Pipeline | Manifest with hashes, versions and access metadata |

## Stage 4: Hybrid RAG — Embeddings, Vector Search & Reranking (Lessons 13–17)

| # | Lesson | What you build |
|---:|---|---|
| 13 | Embeddings, Similarity Metrics & Local Vector Indexing (SQLite/DuckDB + Qdrant/pgvector) | Local vector index with cosine similarity search |
| 14 | Hybrid Retrieval: Combining BM25 Lexical Search + Dense Vectors with Reciprocal Rank Fusion (RRF) | Hybrid retriever fusing lexical and dense ranks |
| 15 | Pre-Retrieval Access Control (RBAC Metadata Filtering) & Freshness Boosts | Metadata filters applied before ranking, plus freshness boosts |
| 16 | Cross-Encoder Reranking: Reordering Candidates for Precision | Reranker over the fused candidate list |
| 17 | Query Rewriting, Multi-Query Expansion & Diagnosing Why Retrieval Missed the Right Chunk | Query rewriting and a retrieval-failure diagnosis checklist |

## Stage 5: Grounded Generation, Citations & Abstention (Lessons 18–21)

| # | Lesson | What you build |
|---:|---|---|
| 18 | Grounded Prompting: Enforcing Span-Level Citations Tied to Retrieved Chunk IDs | Answer format with citations pointing at exact spans |
| 19 | Automated Citation Verification & Catching Unsupported Claims Before They Reach Users | Verifier that rejects citations that do not support the claim |
| 20 | Handling Conflicting Policies, Ambiguous Queries & Clean Abstention ("I Don't Have Verified Evidence") | Conflict handling, clarifying questions and abstention |
| 21 | Milestone 2 — Shipping a Tested, Citation-Verified Hybrid RAG Engine | End-to-end RAG engine with tests |

## Stage 6: Tool Calling, MCP Servers & Custom Agent Loops (Lessons 22–26)

| # | Lesson | What you build |
|---:|---|---|
| 22 | Tool Calling from First Principles: Building an Explicit, Bounded Python Agent Harness | Minimal agent harness written without a framework |
| 23 | Designing Safe Tool Contracts: Strict Input Schemas, Idempotency, Read-Only vs. Write Tools | Typed tool contracts with idempotency keys |
| 24 | Building a Python MCP (Model Context Protocol) Tool Server (Knowledge + Ticketing Tools) | MCP server exposing search and ticket-draft tools |
| 25 | Consuming MCP Tools & Resource Discovery from a Python Client | MCP client that discovers and calls tools and resources |
| 26 | Loop Guards, Max-Step Budgets, Context Compaction & Preventing Infinite Tool-Call Spirals | Step budgets, repeated-call detection and context compaction |

## Stage 7: Production Agent Frameworks, Durable State & Human-in-the-Loop (Lessons 27–32)

| # | Lesson | What you build |
|---:|---|---|
| 27 | Type-Safe Agents with PydanticAI 2.x: Typed Agents, Dependency Injection & Structured Results | PydanticAI agent with injected dependencies |
| 28 | PydanticAI Deferred Tool Approvals: Holding Write Actions for Review | Deferred approval flow for write tools |
| 29 | Stateful Workflows with LangGraph 1.3.x: Directed State Graphs, Nodes & Conditional Edges | LangGraph state graph for the help-desk flow |
| 30 | LangGraph SQLite/PostgreSQL Checkpointing & Crash Recovery | Durable checkpoints and resume after a crash |
| 31 | Human-in-the-Loop `interrupt()` Ticket Approval Queue: Drafting, Reviewing & Executing Support Tickets Safely | Approval queue that pauses before any ticket is submitted |
| 32 | Multi-Agent Handoffs & Routing (Comparing Custom Harness, PydanticAI, LangGraph & OpenAI Agents SDK) | Router with handoffs, plus a framework comparison |

## Stage 8: Agent Security, Prompt-Injection Defense & Red-Teaming (Lessons 33–36)

| # | Lesson | What you build |
|---:|---|---|
| 33 | Direct & Indirect Prompt Injection: How Injected Instructions Reach RAG Corpora and Tool Outputs | Local demonstrations of injection paths in your own lab |
| 34 | Input/Output Guardrails, Data-vs-Instruction Separation & Least-Privilege Tool Sandboxing | Guardrails and sandboxed tool permissions |
| 35 | Preventing Data Exfiltration, PII Leakage & Unauthorized Cross-Tenant Retrieval | Tenant isolation and output leak checks |
| 36 | Automated Security Red-Teaming with Promptfoo & Regression-Locking Every Finding | Promptfoo security suite wired into tests |

## Stage 9: Evaluation, Tracing & Reliability Engineering (Lessons 37–42)

| # | Lesson | What you build |
|---:|---|---|
| 37 | Golden Datasets & Retrieval Metrics: Recall@K, MRR, Context Precision & Context Recall | Golden dataset and retrieval metric report |
| 38 | Answer Evaluation in `pytest` with DeepEval (Faithfulness & Answer Relevancy) | DeepEval answer tests in pytest |
| 39 | Agent Trajectory & Tool/Argument Correctness in DeepEval (Plan Adherence) | Trajectory tests for tool choice and arguments |
| 40 | OpenTelemetry GenAI Tracing & PII-Safe Sanitized Logs | Traced agent spans with sanitized logs |
| 41 | Latency & Token Cost Budgets and Prompt Caching | Cost/latency budget report and caching |
| 42 | CI Quality Gates, Prompt/Model A/B Regression Testing & Graceful Degradation Under API Outages | CI gate that blocks regressions |

## Stage 10: Restricted Pilot Deployment & End-to-End Capstone (Lessons 43–48)

| # | Lesson | What you build |
|---:|---|---|
| 43 | Packaging the Agent Behind a Typed FastAPI Streaming Service with Health Checks | FastAPI service with streaming responses |
| 44 | Rate Limits, Circuit Breakers & Graceful Degradation | Protective limits around model and tool calls |
| 45 | Cost-Aware Model Routing (Small vs. Frontier Models) & Budget Alerts | Router that sends easy questions to smaller models |
| 46 | Capstone Part 1 — Assemble the Help-Desk Agent: Hybrid RAG + MCP Server | Integrated retrieval and MCP tools |
| 47 | Capstone Part 2 — LangGraph Human-in-the-Loop Ticket Approvals + Security Defenses | Durable approval flow with security guardrails |
| 48 | Capstone Part 3 — Full DeepEval + Promptfoo CI Suite, OpenTelemetry Traces & Pilot Runbook | Evaluation suite, traces and restricted-pilot runbook |

---

## Course Introduction (built last)

A 10+ minute Course Introduction is produced after Lesson 48 and placed first on Udemy (Free Preview) and in the YouTube course.
