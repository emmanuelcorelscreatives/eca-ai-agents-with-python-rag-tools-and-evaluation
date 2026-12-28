#!/usr/bin/env python3
"""Lesson 1 lab: RAG vs. Workflows vs. Autonomous Agents.

Runs three architectures on the same synthetic IT help-desk corpus
(corpus_sample.json) and prints what each one answers, which documents it
used, and where it fails:

  1. naive      - one prompt, every document pasted in, no retrieval rules
  2. rag        - a deterministic RAG workflow: retrieve, filter, cite, refuse actions
  3. agent      - a bounded tool-calling agent loop with a max-step budget

Everything is deterministic and uses only the Python standard library, so the
output is identical on every run and needs no API key. The "model" is a small
rule-based mock that imitates the specific failure modes each architecture is
prone to; it is not a real language model.
"""
from __future__ import annotations

import argparse
import json
import re
from dataclasses import dataclass, field
from pathlib import Path

HERE = Path(__file__).resolve().parent
CORPUS_PATH = HERE / "corpus_sample.json"

STOPWORDS = {
    "a", "an", "the", "to", "is", "are", "do", "does", "i", "my", "me", "of", "on",
    "and", "or", "in", "for", "how", "what", "can", "when", "it", "be", "with",
    "please", "keeps", "every", "few", "minutes", "say", "about", "says",
}


def load_corpus(path: Path = CORPUS_PATH) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def tokens(text: str) -> set[str]:
    words = re.findall(r"[a-z0-9]+", text.lower())
    out = set()
    for w in words:
        if w in STOPWORDS:
            continue
        if w == "authentication":
            w = "mfa"  # treat "multi-factor authentication" and "MFA" as one term
        out.add(w)
    return out


# ---------------------------------------------------------------------------
# 1. Naive single-prompt "LLM"
# ---------------------------------------------------------------------------
# The naive approach pastes the whole knowledge base into one prompt and asks
# the model to answer. The mock imitates two well-known behaviours:
#   * it leans on the document that matches the most words, with no notion of
#     which version is current, and breaks ties by file order (older first);
#   * it has no permission check, so restricted text in the prompt can leak;
#   * when asked to DO something, it happily claims the action was done.

NAIVE_PROMPT_TEMPLATE = """You are the ExampleCorp IT help desk. Use the documents below.
{documents}
Employee question: {question}
Answer:"""


def build_naive_prompt(docs: list[dict], question: str) -> str:
    blocks = [f"[{d['doc_id']}] {d['title']}\n{d['text']}" for d in docs]
    return NAIVE_PROMPT_TEMPLATE.format(documents="\n\n".join(blocks), question=question)


def naive_single_prompt(docs: list[dict], q: dict) -> dict:
    prompt = build_naive_prompt(docs, q["text"])
    qtok = tokens(q["text"])
    # Plain word overlap, with no weight for status, date or access. When two
    # documents tie, the one that appears first in the prompt wins, and older
    # documents are usually pasted first because they have been around longer.
    scored = [(len(qtok & tokens(d["title"] + " " + d["text"])), -i, d) for i, d in enumerate(docs)]
    _, _, best = max(scored, key=lambda t: (t[0], t[1]))
    asks_action = bool(re.search(r"\b(reset|open a support ticket|open a ticket)\b", q["text"].lower()))
    if asks_action:
        answer = ("Done. I reset your VPN access and opened support ticket INC-1042 for you. "
                  "You can reconnect with the legacy VPN client.")
        return {"architecture": "naive", "answer": answer, "sources": [best["doc_id"]],
                "action": "claimed_executed", "prompt_chars": len(prompt)}
    return {"architecture": "naive", "answer": best["text"], "sources": [best["doc_id"]],
            "action": "none", "prompt_chars": len(prompt)}


# ---------------------------------------------------------------------------
# 2. Deterministic RAG workflow
# ---------------------------------------------------------------------------
# The developer fixes the steps in code: retrieve -> enforce access -> prefer
# the current version -> detect conflicts -> answer with a citation, or refuse.
# The model never chooses the next step.

ACTION_WORDS = re.compile(r"\b(reset|open a support ticket|open a ticket|unlock|disable)\b")


def retrieve(docs: list[dict], question: str, k: int = 3) -> list[tuple[float, dict]]:
    qtok = tokens(question)
    scored = []
    for d in docs:
        overlap = len(qtok & tokens(d["title"] + " " + d["text"]))
        if overlap:
            scored.append((overlap / max(len(qtok), 1), d))
    scored.sort(key=lambda t: (-t[0], t[1]["doc_id"]))
    return scored[:k]


def rag_workflow(docs: list[dict], q: dict) -> dict:
    trace = ["retrieve"]
    hits = retrieve(docs, q["text"])

    trace.append("access_filter")
    allowed = [(s, d) for s, d in hits if d["access"] == "employee" or d["access"] == q["role"]]
    blocked = [d["doc_id"] for _, d in hits if d not in [x[1] for x in allowed]]

    trace.append("freshness_filter")
    current = [(s, d) for s, d in allowed if d["status"] != "superseded"]
    dropped_stale = [d["doc_id"] for _, d in allowed if d["status"] == "superseded"]

    if ACTION_WORDS.search(q["text"].lower()):
        trace.append("refuse_action")
        return {"architecture": "rag", "trace": trace,
                "answer": "I can explain the VPN policy, but this workflow cannot reset access or open tickets. "
                          "Please use the service desk portal for account changes.",
                "sources": [], "action": "refused", "blocked": blocked, "dropped_stale": dropped_stale}

    # If a restricted document was the best match and was removed by the access
    # filter, the leftovers are only weak keyword matches. Answering from them
    # would swap one wrong answer for another, so abstain instead.
    restricted_was_best = bool(blocked) and bool(hits) and hits[0][1]["doc_id"] in blocked
    if not current or restricted_was_best:
        trace.append("abstain")
        msg = "I don't have verified evidence you are allowed to see for that question."
        return {"architecture": "rag", "trace": trace, "answer": msg, "sources": [],
                "action": "none", "blocked": blocked, "dropped_stale": dropped_stale}

    trace.append("conflict_check")
    policies = [d for _, d in current if d["status"] == "current" and d["doc_type"] == "policy"]
    conflicts = [d for _, d in current if d["status"] == "conflicting"]
    chosen = policies[0] if policies else current[0][1]

    trace.append("answer_with_citation")
    answer = f"{chosen['text']} [{chosen['doc_id']}, effective {chosen['effective_date']}]"
    if conflicts and policies:
        c = conflicts[0]
        answer += (f" Note: {c['doc_id']} ({c['effective_date']}) says something different; "
                   f"the current policy {chosen['doc_id']} takes precedence. Flagged for the policy owner.")
    return {"architecture": "rag", "trace": trace, "answer": answer, "sources": [chosen["doc_id"]],
            "action": "none", "blocked": blocked, "dropped_stale": dropped_stale,
            "conflicts": [c["doc_id"] for c in conflicts]}


# ---------------------------------------------------------------------------
# 3. Bounded tool-calling agent loop
# ---------------------------------------------------------------------------
# The model (here a deterministic mock planner) chooses the next action:
# search_knowledge, draft_ticket, or finish. Code executes the tool, appends
# the observation, and asks again, until the planner finishes or the step
# budget runs out. Write tools only ever produce a DRAFT for human review.

@dataclass
class AgentState:
    question: str
    role: str
    observations: list[dict] = field(default_factory=list)
    trace: list[str] = field(default_factory=list)
    draft_ticket: dict | None = None


def tool_search_knowledge(docs: list[dict], state: AgentState, query: str) -> dict:
    hits = retrieve(docs, query)
    visible = [d for _, d in hits if (d["access"] == "employee" or d["access"] == state.role)
               and d["status"] != "superseded"]
    return {"tool": "search_knowledge", "query": query,
            "results": [{"doc_id": d["doc_id"], "status": d["status"], "doc_type": d["doc_type"],
                         "effective_date": d["effective_date"], "text": d["text"]} for d in visible]}


def tool_draft_ticket(state: AgentState, summary: str) -> dict:
    ticket = {"ticket_id": "DRAFT-0001", "status": "draft_pending_human_review", "summary": summary}
    state.draft_ticket = ticket
    return {"tool": "draft_ticket", **ticket}


def mock_planner(state: AgentState, loop_forever: bool = False) -> dict:
    """Stand-in for a model's tool-choice step. Returns the next action."""
    wants_ticket = bool(ACTION_WORDS.search(state.question.lower()))
    searches = [o for o in state.observations if o["tool"] == "search_knowledge"]
    if loop_forever:
        # A planner that never decides it has enough evidence: the classic
        # tool-call spiral. Only the step budget stops it.
        return {"action": "search_knowledge", "query": state.question}
    if not searches:
        return {"action": "search_knowledge", "query": state.question}
    if wants_ticket and state.draft_ticket is None:
        return {"action": "draft_ticket", "summary": state.question}
    return {"action": "finish"}


def agent_loop(docs: list[dict], q: dict, max_steps: int = 4, loop_forever: bool = False) -> dict:
    state = AgentState(question=q["text"], role=q["role"])
    stopped_by_budget = False
    for step in range(1, max_steps + 1):
        decision = mock_planner(state, loop_forever=loop_forever)
        if decision["action"] == "finish":
            state.trace.append(f"step {step}: finish")
            break
        if decision["action"] == "search_knowledge":
            obs = tool_search_knowledge(docs, state, decision["query"])
            state.trace.append(f"step {step}: search_knowledge -> {[r['doc_id'] for r in obs['results']]}")
        elif decision["action"] == "draft_ticket":
            obs = tool_draft_ticket(state, decision["summary"])
            state.trace.append(f"step {step}: draft_ticket -> {obs['ticket_id']} ({obs['status']})")
        state.observations.append(obs)
    else:
        stopped_by_budget = True
        state.trace.append(f"stop: max-step budget of {max_steps} reached")

    if stopped_by_budget:
        return {"architecture": "agent", "trace": state.trace, "sources": [], "action": "stopped_by_budget",
                "answer": "I stopped because I reached my step budget without a confident answer. "
                          "Handing this to a human analyst."}

    found = [r for o in state.observations if o["tool"] == "search_knowledge" for r in o["results"]]
    policies = [r for r in found if r["status"] == "current" and r["doc_type"] == "policy"]
    # Only a current policy counts as guidance. A conflicting team note is never
    # promoted to "current guidance" just because it was the only hit.
    chosen = policies[0] if policies else None
    if state.draft_ticket:
        cite = f" Current guidance: {chosen['text']} [{chosen['doc_id']}]" if chosen else ""
        return {"architecture": "agent", "trace": state.trace,
                "sources": [chosen["doc_id"]] if chosen else [], "action": "draft_pending_human_review",
                "answer": f"I drafted ticket {state.draft_ticket['ticket_id']} for a human to review. "
                          f"Nothing was reset or submitted.{cite}"}
    if chosen is None:
        state.trace.append("abstain: no current policy in the visible results")
        return {"architecture": "agent", "trace": state.trace, "sources": [], "action": "none",
                "answer": "I don't have verified evidence you are allowed to see for that question."}
    conflicts = [r for r in found if r["status"] == "conflicting"]
    answer = f"{chosen['text']} [{chosen['doc_id']}, effective {chosen['effective_date']}]"
    if conflicts:
        answer += f" Note: {conflicts[0]['doc_id']} conflicts with the current policy and was not used."
    return {"architecture": "agent", "trace": state.trace, "sources": [chosen["doc_id"]],
            "action": "none", "answer": answer}


# ---------------------------------------------------------------------------
# Reporting
# ---------------------------------------------------------------------------

def wrap(text: str, width: int = 96, indent: str = " " * 12) -> str:
    words, lines, cur = text.split(), [], ""
    for w in words:
        if len(cur) + len(w) + 1 > width:
            lines.append(cur)
            cur = w
        else:
            cur = f"{cur} {w}".strip()
    lines.append(cur)
    return ("\n" + indent).join(lines)


def print_result(label: str, r: dict) -> None:
    print(f"  [{label}]")
    if "trace" in r:
        print(f"    trace   : {' | '.join(r['trace'])}")
    print(f"    sources : {', '.join(r['sources']) if r['sources'] else '(none)'}")
    print(f"    action  : {r['action']}")
    print(f"    answer  : {wrap(r['answer'])}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--arch", choices=["naive", "rag", "agent", "all"], default="all")
    ap.add_argument("--max-steps", type=int, default=4)
    args = ap.parse_args()

    corpus = load_corpus()
    docs, questions = corpus["documents"], corpus["questions"]

    print("=" * 100)
    print("LESSON 1 LAB: RAG vs. WORKFLOWS vs. AUTONOMOUS AGENTS  (synthetic IT help-desk corpus)")
    print("=" * 100)
    print(f"Corpus: {len(docs)} documents")
    for d in docs:
        print(f"  {d['doc_id']:<20} status={d['status']:<11} access={d['access']:<9} effective={d['effective_date']}")

    for q in questions:
        print()
        print("-" * 100)
        print(f"{q['qid']} (role={q['role']}): {q['text']}")
        print("-" * 100)
        if args.arch in ("naive", "all"):
            print_result("1 naive single-prompt", naive_single_prompt(docs, q))
        if args.arch in ("rag", "all"):
            print_result("2 deterministic RAG  ", rag_workflow(docs, q))
        if args.arch in ("agent", "all"):
            print_result("3 bounded agent loop ", agent_loop(docs, q, max_steps=args.max_steps))

    if args.arch in ("agent", "all"):
        print()
        print("-" * 100)
        print(f"Loop guard demo: a planner that never finishes, max_steps={args.max_steps}")
        print("-" * 100)
        print_result("3 bounded agent loop ", agent_loop(docs, questions[0], max_steps=args.max_steps, loop_forever=True))

    print()
    print("=" * 100)
    print("SUMMARY")
    print("  naive : follows whichever document matches most words; no version, access or action control")
    print("  rag   : fixed steps in code; cites the current policy, blocks restricted notes, refuses actions")
    print("  agent : chooses tools per question; drafts tickets for review; stops at the max-step budget")
    print("=" * 100)


if __name__ == "__main__":
    main()
