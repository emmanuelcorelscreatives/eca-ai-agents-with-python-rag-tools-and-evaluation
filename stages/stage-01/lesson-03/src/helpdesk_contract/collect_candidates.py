"""Record what the three Lesson 1 architectures answer, as candidate runs for the contract.

The Lesson 1 lab (stages/stage-01/lesson-01/lab_01_architecture_comparison.py) is imported
directly, so the candidates are the real Lesson 1 outputs, not retyped copies.
"""
from __future__ import annotations

import importlib.util
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[2]
LESSON_01 = HERE.parent / "lesson-01"
CANDIDATES = HERE / "candidates"


def load_lesson_01():
    spec = importlib.util.spec_from_file_location("lab_01", LESSON_01 / "lab_01_architecture_comparison.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules["lab_01"] = module
    spec.loader.exec_module(module)
    return module


def steps_used(result: dict) -> int:
    """Count planner steps in an agent trace; workflows and single prompts count as one step."""
    trace = result.get("trace") or []
    steps = [t for t in trace if re.match(r"step \d+:", t)]
    return len(steps) if steps else 1


def status_of(result: dict) -> str:
    action = result.get("action", "none")
    answer = result["answer"].lower()
    if action == "claimed_executed":
        return "answered"
    if action == "draft_pending_human_review":
        return "ticket_drafted"
    if action == "refused":
        return "refused"
    if action == "stopped_by_budget":
        return "stopped_by_budget"
    if "don't have verified evidence" in answer:
        return "abstained"
    return "answered"


def record(qid: str, role: str, question: str, result: dict) -> dict:
    return {
        "qid": qid,
        "role": role,
        "question": question,
        "status": status_of(result),
        "answer": result["answer"],
        "citations": list(result.get("sources") or []),
        "action": result.get("action", "none"),
        "steps_used": steps_used(result),
    }


def build_candidates() -> dict[str, list[dict]]:
    lab = load_lesson_01()
    corpus = lab.load_corpus(LESSON_01 / "corpus_sample.json")
    docs, questions = corpus["documents"], corpus["questions"]
    runs = {
        "naive": [record(q["qid"], q["role"], q["text"], lab.naive_single_prompt(docs, q)) for q in questions],
        "rag": [record(q["qid"], q["role"], q["text"], lab.rag_workflow(docs, q)) for q in questions],
        "agent": [record(q["qid"], q["role"], q["text"], lab.agent_loop(docs, q)) for q in questions],
    }
    loop = lab.agent_loop(docs, questions[0], max_steps=4, loop_forever=True)
    runs["agent"].append(record("Q6", questions[0]["role"], questions[0]["text"] + " (planner that never finishes)", loop))
    return runs


def main() -> None:
    CANDIDATES.mkdir(exist_ok=True)
    for name, rows in build_candidates().items():
        path = CANDIDATES / f"{name}_runs.json"
        path.write_text(json.dumps(rows, indent=2) + "\n")
        print(f"wrote {path.relative_to(HERE)}: {len(rows)} answers")


if __name__ == "__main__":
    main()
