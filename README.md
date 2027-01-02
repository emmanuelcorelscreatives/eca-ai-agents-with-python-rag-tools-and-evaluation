# AI Agents with Python: RAG, Tools and Evaluation

> **Start here:** [Commands, Code & Line-by-Line Explanation Guide](COMMANDS_AND_EXPLANATIONS.md) ([PDF version](AI_Agents_Python_2027_Commands_and_Explanations.pdf)). Copy and paste every command and code listing from the course, with a line-by-line explanation of how each one works.

## 2027 curriculum (48 lessons)

The 2027 rebuild plan is in [CURRICULUM_2027.md](CURRICULUM_2027.md): 10 stages, 48 hands-on lessons, plus the Course Introduction built last. Legacy folders (`modules/`, `offline_lab/`, `ingestion_lab/`) remain intact for reference.

- [Stage 1, Lesson 1: RAG vs. Workflows vs. Autonomous Agents (Choosing the Right Architecture)](stages/stage-01/lesson-01/README.md) — architecture comparison lab, 22 pytest checks, and [Lesson 1 cheat sheet](stages/stage-01/lesson-01/Lesson_01_Cheat_Sheet.pdf)
- [Stage 1, Lesson 2: Modern Python AI Workspace Setup (uv, Python 3.13-3.15, pytest, Local Ollama & Provider-Agnostic Config)](stages/stage-01/lesson-02/README.md) — reproducible uv workspace, provider-agnostic config, 20 offline pytest checks, and [Lesson 2 cheat sheet](stages/stage-01/lesson-02/Lesson_02_Cheat_Sheet.pdf)
- [Stage 1, Lesson 3: Designing the Help-Desk Agent Blueprint, Acceptance Contract & Failure Budget](stages/stage-01/lesson-03/README.md) — blueprint, seven executable acceptance criteria, failure budget, 19 offline pytest checks, and [Lesson 3 cheat sheet](stages/stage-01/lesson-03/Lesson_03_Cheat_Sheet.pdf)
- [Stage 1, Lesson 4: Mapping Trust Boundaries: Untrusted Users, Untrusted Docs, Tool Permissions & Data Classification](stages/stage-01/lesson-04/README.md) — trust-boundary map, data-classification table, 11 offline pytest checks, Stage 1 mini-challenge, and [Lesson 4 cheat sheet](stages/stage-01/lesson-04/Lesson_04_Cheat_Sheet.pdf)
- [Stage 2, Lesson 5: Provider-Agnostic Model Clients, Timeouts, Bounded Retries & Version Pinning](stages/stage-02/lesson-05/README.md) — one client interface over mock, Ollama, and cloud APIs, timeouts, bounded retries, version pinning, 13 offline pytest checks, and [Lesson 5 cheat sheet](stages/stage-02/lesson-05/Lesson_05_Cheat_Sheet.pdf)
- [Stage 2, Lesson 6: Deterministic Mock Clients & Replay Fixtures for Fast, Zero-Cost pytest Runs](stages/stage-02/lesson-06/README.md) — recorded fixtures and a replay client for fast, zero-cost pytest runs, and [Lesson 6 cheat sheet](stages/stage-02/lesson-06/Lesson_06_Cheat_Sheet.pdf)
- [Stage 2, Lesson 7: Strict Structured Outputs with Pydantic v2: Designing Answer, Citation & Ticket Schemas](stages/stage-02/lesson-07/README.md) — validated answer, citation and ticket models, and [Lesson 7 cheat sheet](stages/stage-02/lesson-07/Lesson_07_Cheat_Sheet.pdf)
- [Stage 2, Lesson 8: Handling Refusals, Truncation, Validation Retries & Separating Valid JSON from True Content](stages/stage-02/lesson-08/README.md) — retry loop that stops on refusals, retries truncation and validation failures, and rejects well-formed but wrong citations, and [Lesson 8 cheat sheet](stages/stage-02/lesson-08/Lesson_08_Cheat_Sheet.pdf)
- [Stage 3, Lesson 9: Corpus Governance: Inventorying Messy Docs, Stale Policies, Conflicts & Access-Control Metadata](stages/stage-03/lesson-09/README.md) — corpus inventory with status, effective date and access labels, and [Lesson 9 cheat sheet](stages/stage-03/lesson-09/Lesson_09_Cheat_Sheet.pdf)
- [Stage 3, Lesson 10: Clean Extraction from PDF, Markdown, HTML & Tables While Preserving Headings & Provenance](stages/stage-03/lesson-10/README.md) — extractors that keep the heading path and the line or page, and [Lesson 10 cheat sheet](stages/stage-03/lesson-10/Lesson_10_Cheat_Sheet.pdf)
- [Stage 3, Lesson 11: Structure-Aware & Contextual Chunking: Preventing Split-Policy & Lost-Header Failures](stages/stage-03/lesson-11/README.md) — chunker that keeps rules whole and prepends context, and [Lesson 11 cheat sheet](stages/stage-03/lesson-11/Lesson_11_Cheat_Sheet.pdf)
- [Stage 3, Lesson 12: Milestone 1 — Building a Verified Corpus Manifest & Reproducible Ingestion Pipeline](stages/stage-03/lesson-12/README.md) — manifest with hashes, versions, and access metadata, and [Lesson 12 cheat sheet](stages/stage-03/lesson-12/Lesson_12_Cheat_Sheet.pdf)
- [Stage 4, Lesson 13: Embeddings, Similarity Metrics & Local Vector Indexing (SQLite/DuckDB + Qdrant/pgvector)](stages/stage-04/lesson-13/README.md) — local concept embeddings, cosine similarity, and a SQLite vector index, and [Lesson 13 cheat sheet](stages/stage-04/lesson-13/Lesson_13_Cheat_Sheet.pdf)
- [Stage 4, Lesson 14: Hybrid Retrieval: Combining BM25 Lexical Search + Dense Vectors with Reciprocal Rank Fusion (RRF)](stages/stage-04/lesson-14/README.md) — real BM25, the Lesson 13 dense ranking, and reciprocal rank fusion, and [Lesson 14 cheat sheet](stages/stage-04/lesson-14/Lesson_14_Cheat_Sheet.pdf)
- [Stage 4, Lesson 15: Pre-Retrieval Access Control (RBAC Metadata Filtering) & Freshness Boosts](stages/stage-04/lesson-15/README.md) — role filters before ranking, plus freshness boosts, and [Lesson 15 cheat sheet](stages/stage-04/lesson-15/Lesson_15_Cheat_Sheet.pdf)
- [Stage 4, Lesson 16: Cross-Encoder Reranking: Reordering Candidates for Precision](stages/stage-04/lesson-16/README.md) — rerank the fused candidate list with a pair score, and [Lesson 16 cheat sheet](stages/stage-04/lesson-16/Lesson_16_Cheat_Sheet.pdf)
- [Stage 4, Lesson 17: Query Rewriting, Multi-Query Expansion & Diagnosing Why Retrieval Missed the Right Chunk](stages/stage-04/lesson-17/README.md) — rewrite the query, fuse several wordings, and diagnose a missed chunk, and [Lesson 17 cheat sheet](stages/stage-04/lesson-17/Lesson_17_Cheat_Sheet.pdf)
- [Stage 5, Lesson 18: Grounded Prompting: Enforcing Span-Level Citations Tied to Retrieved Chunk IDs](stages/stage-05/lesson-18/README.md) — enforce an answer format with span-level citations tied to retrieved chunk IDs, and [Lesson 18 cheat sheet](stages/stage-05/lesson-18/Lesson_18_Cheat_Sheet.pdf)
- [Stage 5, Lesson 19: Automated Citation Verification & Catching Unsupported Claims Before They Reach Users](stages/stage-05/lesson-19/README.md) — reject citations that do not support the claim, and [Lesson 19 cheat sheet](stages/stage-05/lesson-19/Lesson_19_Cheat_Sheet.pdf)
- [Stage 5, Lesson 20: Handling Conflicting Policies, Ambiguous Queries & Clean Abstention](stages/stage-05/lesson-20/README.md) — handle conflicting policies, ask a clarifying question, and abstain when there is no verified evidence, and [Lesson 20 cheat sheet](stages/stage-05/lesson-20/Lesson_20_Cheat_Sheet.pdf)
- [Stage 5, Lesson 21: Milestone 2 — Shipping a Tested, Citation-Verified Hybrid RAG Engine](stages/stage-05/lesson-21/README.md) — ship a tested citation-verified hybrid RAG engine, and [Lesson 21 cheat sheet](stages/stage-05/lesson-21/Lesson_21_Cheat_Sheet.pdf)
- [Stage 6, Lesson 22: Tool Calling from First Principles: Building an Explicit, Bounded Python Agent Harness](stages/stage-06/lesson-22/README.md) — build an explicit, bounded Python agent harness without a framework, and [Lesson 22 cheat sheet](stages/stage-06/lesson-22/Lesson_22_Cheat_Sheet.pdf)
- [Stage 6, Lesson 23: Designing Safe Tool Contracts: Strict Input Schemas, Idempotency, Read-Only vs. Write Tools](stages/stage-06/lesson-23/README.md) — design typed tool contracts with strict input schemas, idempotency keys, and read-only versus write tools, and [Lesson 23 cheat sheet](stages/stage-06/lesson-23/Lesson_23_Cheat_Sheet.pdf)
- [Stage 6, Lesson 24: Building a Python MCP (Model Context Protocol) Tool Server (Knowledge + Ticketing Tools)](stages/stage-06/lesson-24/README.md) — build a Python MCP tool server that exposes search and ticket-draft tools, and [Lesson 24 cheat sheet](stages/stage-06/lesson-24/Lesson_24_Cheat_Sheet.pdf)
- [Stage 6, Lesson 25: Consuming MCP Tools & Resource Discovery from a Python Client](stages/stage-06/lesson-25/README.md) — build an MCP client that discovers and calls tools and resources, and [Lesson 25 cheat sheet](stages/stage-06/lesson-25/Lesson_25_Cheat_Sheet.pdf)
- [Stage 6, Lesson 26: Loop Guards, Max-Step Budgets, Context Compaction & Preventing Infinite Tool-Call Spirals](stages/stage-06/lesson-26/README.md) — add step budgets, repeated-call detection, and context compaction, and [Lesson 26 cheat sheet](stages/stage-06/lesson-26/Lesson_26_Cheat_Sheet.pdf)
- [Stage 7, Lesson 27: Type-Safe Agents with PydanticAI 2.x: Typed Agents, Dependency Injection & Structured Results](stages/stage-07/lesson-27/README.md) — build a typed PydanticAI agent with injected dependencies and structured results, and [Lesson 27 cheat sheet](stages/stage-07/lesson-27/Lesson_27_Cheat_Sheet.pdf)
- [Stage 7, Lesson 28: PydanticAI Deferred Tool Approvals: Holding Write Actions for Review](stages/stage-07/lesson-28/README.md) — hold a write tool until a reviewer approves or denies it, and [Lesson 28 cheat sheet](stages/stage-07/lesson-28/Lesson_28_Cheat_Sheet.pdf)
- [Stage 7, Lesson 29: Stateful Workflows with LangGraph 1.3.x: Directed State Graphs, Nodes & Conditional Edges](stages/stage-07/lesson-29/README.md) — route a help-desk topic through a LangGraph state graph with conditional edges, and [Lesson 29 cheat sheet](stages/stage-07/lesson-29/Lesson_29_Cheat_Sheet.pdf)
- [Stage 7, Lesson 30: LangGraph SQLite/PostgreSQL Checkpointing & Crash Recovery](stages/stage-07/lesson-30/README.md) — save help-desk graph progress with SqliteSaver and resume the same thread after a crash, and [Lesson 30 cheat sheet](stages/stage-07/lesson-30/Lesson_30_Cheat_Sheet.pdf)
- [Stage 7, Lesson 31: Human-in-the-Loop interrupt() Ticket Approval Queue: Drafting, Reviewing & Executing Support Tickets Safely](stages/stage-07/lesson-31/README.md) — pause a help-desk ticket with interrupt() and resume on approve or reject, and [Lesson 31 cheat sheet](stages/stage-07/lesson-31/Lesson_31_Cheat_Sheet.pdf)
- [Stage 7, Lesson 32: Multi-Agent Handoffs & Routing (Comparing Custom Harness, PydanticAI, LangGraph & OpenAI Agents SDK)](stages/stage-07/lesson-32/README.md) — route a help-desk ticket to a billing, IT, or escalation specialist and compare four frameworks, and [Lesson 32 cheat sheet](stages/stage-07/lesson-32/Lesson_32_Cheat_Sheet.pdf)
- [Stage 8, Lesson 33: Direct & Indirect Prompt Injection: How Injected Instructions Reach RAG Corpora and Tool Outputs](stages/stage-08/lesson-33/README.md) — show direct user injection and indirect injection through a poisoned RAG document and a poisoned tool output, and [Lesson 33 cheat sheet](stages/stage-08/lesson-33/Lesson_33_Cheat_Sheet.pdf)
- [Stage 8, Lesson 34: Input/Output Guardrails, Data-vs-Instruction Separation & Least-Privilege Tool Sandboxing](stages/stage-08/lesson-34/README.md) — add input and output guardrails, XML and JSON untrusted envelopes, and a least-privilege tool sandbox, and [Lesson 34 cheat sheet](stages/stage-08/lesson-34/Lesson_34_Cheat_Sheet.pdf)
- [Stage 8, Lesson 35: Preventing Data Exfiltration, PII Leakage & Unauthorized Cross-Tenant Retrieval](stages/stage-08/lesson-35/README.md) — scope retrieval to the caller tenant before ranking, redact PII, and block egress URLs, and [Lesson 35 cheat sheet](stages/stage-08/lesson-35/Lesson_35_Cheat_Sheet.pdf)
- [Stage 8, Lesson 36: Automated Security Red-Teaming with Promptfoo & Regression-Locking Every Finding](stages/stage-08/lesson-36/README.md) — wire a local Promptfoo security suite into pytest and lock prompt injection, cross-tenant leak, PII exfiltration, and unauthorized tool call, and [Lesson 36 cheat sheet](stages/stage-08/lesson-36/Lesson_36_Cheat_Sheet.pdf)
- [Stage 9, Lesson 37: Golden Datasets & Retrieval Metrics: Recall@K, MRR, Context Precision & Context Recall](stages/stage-09/lesson-37/README.md) — build a golden dataset and a retrieval metric report for Recall@K, MRR, context precision, and context recall, and [Lesson 37 cheat sheet](stages/stage-09/lesson-37/Lesson_37_Cheat_Sheet.pdf)
- [Stage 9, Lesson 38: Answer Evaluation in pytest with DeepEval (Faithfulness & Answer Relevancy)](stages/stage-09/lesson-38/README.md) — build DeepEval answer tests in pytest for faithfulness and answer relevancy, and [Lesson 38 cheat sheet](stages/stage-09/lesson-38/Lesson_38_Cheat_Sheet.pdf)
- [Stage 9, Lesson 39: Agent Trajectory & Tool/Argument Correctness in DeepEval (Plan Adherence)](stages/stage-09/lesson-39/README.md) — test trajectory, tool choice, and tool arguments with DeepEval, and [Lesson 39 cheat sheet](stages/stage-09/lesson-39/Lesson_39_Cheat_Sheet.pdf)
- [Stage 9, Lesson 40: OpenTelemetry GenAI Tracing & PII-Safe Sanitized Logs](stages/stage-09/lesson-40/README.md) — trace agent runs with OpenTelemetry and remove personal information from logs and traces, and [Lesson 40 cheat sheet](stages/stage-09/lesson-40/Lesson_40_Cheat_Sheet.pdf)
- [Stage 9, Lesson 41: Latency & Token Cost Budgets and Prompt Caching](stages/stage-09/lesson-41/README.md) — measure latency and token costs against budgets and build a prompt cache, and [Lesson 41 cheat sheet](stages/stage-09/lesson-41/Lesson_41_Cheat_Sheet.pdf)
- [Stage 9, Lesson 42: CI Quality Gates, Prompt/Model A/B Regression Testing & Graceful Degradation Under API Outages](stages/stage-09/lesson-42/README.md) — build CI quality gates, test prompt and model changes, and handle API outages, [Lesson 42 challenge](stages/stage-09/lesson-42/challenge/README.md), and [Lesson 42 cheat sheet](stages/stage-09/lesson-42/Lesson_42_Cheat_Sheet.pdf)
- [Stage 10, Lesson 43: Packaging the Agent Behind a Typed FastAPI Streaming Service with Health Checks](stages/stage-10/lesson-43/README.md) — package the agent as a typed FastAPI streaming service with health checks, [Lesson 43 challenge](stages/stage-10/lesson-43/challenge/README.md), and [Lesson 43 cheat sheet](stages/stage-10/lesson-43/Lesson_43_Cheat_Sheet.pdf)
- [Stage 10, Lesson 44: Rate Limits, Circuit Breakers & Graceful Degradation](stages/stage-10/lesson-44/README.md) — add rate limits, circuit breakers, and graceful degradation, [Lesson 44 challenge](stages/stage-10/lesson-44/challenge/README.md), and [Lesson 44 cheat sheet](stages/stage-10/lesson-44/Lesson_44_Cheat_Sheet.pdf)
- [Stage 10, Lesson 45: Cost-Aware Model Routing (Small vs. Frontier Models) & Budget Alerts](stages/stage-10/lesson-45/README.md) — route requests between small and frontier models and enforce per-tenant budgets, [Lesson 45 challenge](stages/stage-10/lesson-45/challenge/README.md), and [Lesson 45 cheat sheet](stages/stage-10/lesson-45/Lesson_45_Cheat_Sheet.pdf)
- [Stage 10, Lesson 46: Capstone Part 1 — Assemble the Help-Desk Agent: Hybrid RAG + MCP Server](stages/stage-10/lesson-46/README.md) — assemble a help-desk agent with hybrid RAG and an MCP server, [Lesson 46 challenge](stages/stage-10/lesson-46/challenge/README.md), and [Lesson 46 cheat sheet](stages/stage-10/lesson-46/Lesson_46_Cheat_Sheet.pdf)
- [Stage 10, Lesson 47: Capstone Part 2 — LangGraph Human-in-the-Loop Ticket Approvals + Security Defenses](stages/stage-10/lesson-47/README.md) — add human approval for tickets with LangGraph and defend against prompt injection and data leaks, [Lesson 47 challenge](stages/stage-10/lesson-47/challenge/README.md), and [Lesson 47 cheat sheet](stages/stage-10/lesson-47/Lesson_47_Cheat_Sheet.pdf)
- [Stage 10, Lesson 48: Capstone Part 3: Full DeepEval + Promptfoo CI Suite, OpenTelemetry Traces & Pilot Runbook (2027)](stages/stage-10/lesson-48/README.md) — combine DeepEval, Promptfoo, and OpenTelemetry into a release gate and write a restricted-pilot runbook, [Lesson 48 challenge](stages/stage-10/lesson-48/challenge/README.md), and [Lesson 48 cheat sheet](stages/stage-10/lesson-48/Lesson_48_Cheat_Sheet.pdf)


Emmanuel Corels Academy

Go beyond an impressive demo and build a help-desk assistant you can inspect, test and hand over. You’ll work with fictional internal documents covering common IT questions, including outdated guidance, conflicting procedures and restricted notes. Using Python, Pydantic, pytest, a local document index and SQLite, you’ll develop retrieval, grounded answers, controlled tools and a ticket-review workflow. The final project brings those pieces together with evaluation results, sanitized traces and a restricted-pilot runbook. The course assumes intermediate Python; live model exercises require authorized API access, while mocks support routine tests. No real company documents or live ticketing system are required.

## Using these materials

Work through the modules in order. Each lesson page identifies its objective and supplied resources. Read setup instructions in each resource before running commands; examples can be lesson-specific rather than parts of one runnable application. Use an isolated practice environment and synthetic data, not production credentials or systems. Cloud and hosted-service exercises may incur charges; review prerequisites and cleanup instructions first.

Expected results in exercises are expectations, not a claim that a test was executed on your machine. Retain your observations and compare them with the stated checks.

### Get the complete materials and prepare Ubuntu

- **ZIP (no Git needed):** Download the full repository ZIP from the course's
  repository link (Code > Download ZIP), or use the complete ZIP supplied with
  the course. Extract the whole archive. Open a terminal in the extracted
  directory containing this `README.md`, `modules/`, `offline_lab/` and
  `ingestion_lab/`. Single-lesson downloads do not contain the full labs.
- **Git:** If Git is available, copy the HTTPS clone URL from the course's
  repository link, run `git clone <HTTPS-URL>` (replace the placeholder), then
  `cd` into the cloned directory. Use the ZIP route if Git is unavailable.

On Ubuntu 24.04 with the distribution's Python 3.12, have the matching venv
package available **before** running `python3.12 -m venv` in Lesson 4 or the
optional Lesson 20 PDF setup. On a machine you administer, the matching
Ubuntu package is `python3.12-venv` (`python3-venv` also pulls it in for the
default Python on Ubuntu 24.04). If `venv` reports that `ensurepip` is missing,
ask the lab administrator to provide that package on a managed machine; don't
continue with the incomplete environment. Once the prerequisite is present,
create a fresh environment. The standard-library offline companion below
can run without a virtual environment.

## Runnable offline companion

Start with [the secret-free help-desk lab](offline_lab/README.md) for integrated
retrieval, citation, tool, approval and evaluation exercises using deterministic
mocks. It requires only Python’s standard library; it does not replace the
lesson-specific semantic-index and live-model exercises.

## Curriculum

### 1. Welcome and the Help-Desk Assistant Blueprint

- [1. Course Introduction and Landing-Page Video](modules/01/lessons/01-course-introduction-and-landing-page-video/README.md)
- [2. RAG, Workflows and Agents](modules/01/lessons/02-rag-workflows-and-agents/README.md)
- [3. Define the Help-Desk Use Case](modules/01/lessons/03-define-the-help-desk-use-case/README.md)
- [4. Prepare the Python Environment](modules/01/lessons/04-prepare-the-python-environment/README.md)
- [5. Map the Trust Boundaries](modules/01/lessons/05-map-the-trust-boundaries/README.md)
- [6. Write the Project Acceptance Contract](modules/01/lessons/06-write-the-project-acceptance-contract/README.md)

### 2. Model APIs, Configuration and Credentials

- [7. Understand Request and Response Structure](modules/02/lessons/07-understand-request-and-response-structure/README.md)
- [8. Make a Minimal Python API Call](modules/02/lessons/08-make-a-minimal-python-api-call/README.md)
- [9. Manage Credentials and Configuration](modules/02/lessons/09-manage-credentials-and-configuration/README.md)
- [10. Set Timeouts and Bounded Retries](modules/02/lessons/10-set-timeouts-and-bounded-retries/README.md)
- [11. Track Model and SDK Versions](modules/02/lessons/11-track-model-and-sdk-versions/README.md)
- [12. Test with a Mock Client](modules/02/lessons/12-test-with-a-mock-client/README.md)

### 3. Structured Outputs and Application Contracts

- [13. Design Answer and Ticket Schemas](modules/03/lessons/13-design-answer-and-ticket-schemas/README.md)
- [14. Request Structured Model Output](modules/03/lessons/14-request-structured-model-output/README.md)
- [15. Validate with Pydantic](modules/03/lessons/15-validate-with-pydantic/README.md)
- [16. Handle Refusal, Truncation and Invalid Output](modules/03/lessons/16-handle-refusal-truncation-and-invalid-output/README.md)
- [17. Separate Valid Structure from True Content](modules/03/lessons/17-separate-valid-structure-from-true-content/README.md)
- [18. Milestone 1: Deliver a Typed Response Layer](modules/03/lessons/18-milestone-1-deliver-a-typed-response-layer/README.md)

### 4. Prepare and Govern the Document Collection

- [19. Inventory the Internal Documents](modules/04/lessons/19-inventory-the-internal-documents/README.md)
- [20. Extract Text from Common Formats](modules/04/lessons/20-extract-text-from-common-formats/README.md)
- [21. Preserve Structure and Provenance](modules/04/lessons/21-preserve-structure-and-provenance/README.md)
- [22. Handle Duplicates and Stale Policies](modules/04/lessons/22-handle-duplicates-and-stale-policies/README.md)
- [23. Define Document Access Rules](modules/04/lessons/23-define-document-access-rules/README.md)
- [24. Milestone 2: Produce the Corpus Manifest](modules/04/lessons/24-milestone-2-produce-the-corpus-manifest/README.md)

### 5. Chunking, Embeddings and Indexing

- [25. Choose Chunk Boundaries](modules/05/lessons/25-choose-chunk-boundaries/README.md)
- [26. Evaluate Chunk Size and Overlap](modules/05/lessons/26-evaluate-chunk-size-and-overlap/README.md)
- [27. Create Document Embeddings](modules/05/lessons/27-create-document-embeddings/README.md)
- [28. Store Vectors and Metadata](modules/05/lessons/28-store-vectors-and-metadata/README.md)
- [29. Update and Delete Indexed Content](modules/05/lessons/29-update-and-delete-indexed-content/README.md)
- [30. Milestone 3: Rebuild the Index Reliably](modules/05/lessons/30-milestone-3-rebuild-the-index-reliably/README.md)

### 6. Retrieval That Finds the Right Evidence

- [31. Implement Semantic Retrieval](modules/06/lessons/31-implement-semantic-retrieval/README.md)
- [32. Apply Trusted Access Filters](modules/06/lessons/32-apply-trusted-access-filters/README.md)
- [33. Add Keyword and Hybrid Search](modules/06/lessons/33-add-keyword-and-hybrid-search/README.md)
- [34. Rerank and Deduplicate Evidence](modules/06/lessons/34-rerank-and-deduplicate-evidence/README.md)
- [35. Tune Retrieval with Known Questions](modules/06/lessons/35-tune-retrieval-with-known-questions/README.md)
- [36. Milestone 4: Deliver the Retrieval Baseline](modules/06/lessons/36-milestone-4-deliver-the-retrieval-baseline/README.md)

### 7. Grounded Answers, References and Uncertainty

- [37. Build the Evidence-Aware Prompt](modules/07/lessons/37-build-the-evidence-aware-prompt/README.md)
- [38. Map Claims to Source IDs](modules/07/lessons/38-map-claims-to-source-ids/README.md)
- [39. Validate Citation Existence and Support](modules/07/lessons/39-validate-citation-existence-and-support/README.md)
- [40. Respond When Evidence Is Insufficient](modules/07/lessons/40-respond-when-evidence-is-insufficient/README.md)
- [41. Handle Conflicting and Outdated Sources](modules/07/lessons/41-handle-conflicting-and-outdated-sources/README.md)
- [42. Milestone 5: Answer with Traceable Evidence](modules/07/lessons/42-milestone-5-answer-with-traceable-evidence/README.md)

### 8. Tool Calling and Bounded Agent Control

- [43. Describe Narrowly Scoped Tools](modules/08/lessons/43-describe-narrowly-scoped-tools/README.md)
- [44. Build the Tool-Calling Loop](modules/08/lessons/44-build-the-tool-calling-loop/README.md)
- [45. Enforce an Allowlisted Dispatcher](modules/08/lessons/45-enforce-an-allowlisted-dispatcher/README.md)
- [46. Authorize Every Tool Operation](modules/08/lessons/46-authorize-every-tool-operation/README.md)
- [47. Bound Steps, Time and Token Use](modules/08/lessons/47-bound-steps-time-and-token-use/README.md)
- [48. Milestone 6: Test the Controlled Tool Loop](modules/08/lessons/48-milestone-6-test-the-controlled-tool-loop/README.md)

### 9. Human Approval and Support Ticket Drafts

- [49. Define the Ticket Draft Contract](modules/09/lessons/49-define-the-ticket-draft-contract/README.md)
- [50. Create a Reviewable Preview](modules/09/lessons/50-create-a-reviewable-preview/README.md)
- [51. Persist Draft and Approval State](modules/09/lessons/51-persist-draft-and-approval-state/README.md)
- [52. Bind Approval to the Exact Payload](modules/09/lessons/52-bind-approval-to-the-exact-payload/README.md)
- [53. Prevent Replay and Duplicate Submission](modules/09/lessons/53-prevent-replay-and-duplicate-submission/README.md)
- [54. Milestone 7: Deliver the Approval Workflow](modules/09/lessons/54-milestone-7-deliver-the-approval-workflow/README.md)

### 10. Prompt-Injection Testing and Defensive Design

- [55. Recognize Direct and Indirect Injection](modules/10/lessons/55-recognize-direct-and-indirect-injection/README.md)
- [56. Build a Synthetic Adversarial Corpus](modules/10/lessons/56-build-a-synthetic-adversarial-corpus/README.md)
- [57. Test Instruction and Citation Manipulation](modules/10/lessons/57-test-instruction-and-citation-manipulation/README.md)
- [58. Test Unauthorized Tool and Data Requests](modules/10/lessons/58-test-unauthorized-tool-and-data-requests/README.md)
- [59. Use Layered Controls](modules/10/lessons/59-use-layered-controls/README.md)
- [60. Milestone 8: Document Security Regression Cases](modules/10/lessons/60-milestone-8-document-security-regression-cases/README.md)

### 11. Evaluation: Retrieval, Answers and Actions

- [61. Build a Labeled Evaluation Set](modules/11/lessons/61-build-a-labeled-evaluation-set/README.md)
- [62. Measure Retrieval Quality](modules/11/lessons/62-measure-retrieval-quality/README.md)
- [63. Score Grounded Answers and Abstention](modules/11/lessons/63-score-grounded-answers-and-abstention/README.md)
- [64. Evaluate Ticket and Approval Behavior](modules/11/lessons/64-evaluate-ticket-and-approval-behavior/README.md)
- [65. Use Model-Based Judges Carefully](modules/11/lessons/65-use-model-based-judges-carefully/README.md)
- [66. Milestone 9: Produce an Evaluation Report](modules/11/lessons/66-milestone-9-produce-an-evaluation-report/README.md)

### 12. Automated Tests, Failure Recovery and Reliability

- [67. Unit-Test Deterministic Components](modules/12/lessons/67-unit-test-deterministic-components/README.md)
- [68. Integration-Test the Retrieval Path](modules/12/lessons/68-integration-test-the-retrieval-path/README.md)
- [69. Test the Approval State Machine](modules/12/lessons/69-test-the-approval-state-machine/README.md)
- [70. Simulate External Failures](modules/12/lessons/70-simulate-external-failures/README.md)
- [71. Run Regression Checks Automatically](modules/12/lessons/71-run-regression-checks-automatically/README.md)
- [72. Milestone 10: Reproduce and Fix a Failure](modules/12/lessons/72-milestone-10-reproduce-and-fix-a-failure/README.md)

### 13. Monitoring, Privacy and Cost Control

- [73. Trace a Request End to End](modules/13/lessons/73-trace-a-request-end-to-end/README.md)
- [74. Choose What to Log and Redact](modules/13/lessons/74-choose-what-to-log-and-redact/README.md)
- [75. Track Tokens, Latency and Cost](modules/13/lessons/75-track-tokens-latency-and-cost/README.md)
- [76. Enforce Per-Request Budgets](modules/13/lessons/76-enforce-per-request-budgets/README.md)
- [77. Cache Without Crossing Access Boundaries](modules/13/lessons/77-cache-without-crossing-access-boundaries/README.md)
- [78. Milestone 11: Build the Operations View](modules/13/lessons/78-milestone-11-build-the-operations-view/README.md)

### 14. Deploy and Operate a Restricted Pilot

- [79. Package a Small Python Service](modules/14/lessons/79-package-a-small-python-service/README.md)
- [80. Add Authentication and Authorization Boundaries](modules/14/lessons/80-add-authentication-and-authorization-boundaries/README.md)
- [81. Separate Development and Deployment Secrets](modules/14/lessons/81-separate-development-and-deployment-secrets/README.md)
- [82. Release with Health Checks and a Smoke Test](modules/14/lessons/82-release-with-health-checks-and-a-smoke-test/README.md)
- [83. Plan Rollback and Corpus Changes](modules/14/lessons/83-plan-rollback-and-corpus-changes/README.md)
- [84. Milestone 12: Write the Pilot Runbook](modules/14/lessons/84-milestone-12-write-the-pilot-runbook/README.md)

### 15. Capstone: Company Help-Desk Assistant

- [85. Review the Final Acceptance Contract](modules/15/lessons/85-review-the-final-acceptance-contract/README.md)
- [86. Complete the Document and Retrieval Workflow](modules/15/lessons/86-complete-the-document-and-retrieval-workflow/README.md)
- [87. Complete Grounded Answers and Ticket Drafting](modules/15/lessons/87-complete-grounded-answers-and-ticket-drafting/README.md)
- [88. Run Evaluation and Adversarial Tests](modules/15/lessons/88-run-evaluation-and-adversarial-tests/README.md)
- [89. Demonstrate Monitoring and Failure Handling](modules/15/lessons/89-demonstrate-monitoring-and-failure-handling/README.md)
- [90. Project 1: Present and Hand Over the Assistant](modules/15/lessons/90-project-1-present-and-hand-over-the-assistant/README.md)
