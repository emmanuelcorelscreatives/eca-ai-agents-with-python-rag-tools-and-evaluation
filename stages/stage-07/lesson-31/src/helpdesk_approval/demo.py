"""Offline Lesson 31 demos. The approval queue pauses in SQLite. No provider is called."""

import argparse
import sqlite3
from importlib.metadata import version
from pathlib import Path

from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.types import Command

from helpdesk_approval.graph import START_STATE, build_graph, thread
from helpdesk_approval.naive import submit_without_review

DB = Path("out/approvals.sqlite")
APPROVE = thread("ticket-approve")
REJECT = thread("ticket-reject")


def interrupt_payload(result: dict):
    items = result.get("__interrupt__") or []
    if not items:
        return None
    first = items[0]
    return getattr(first, "value", first)


def case_version() -> None:
    print("langgraph", version("langgraph"))
    print("langgraph-checkpoint-sqlite", version("langgraph-checkpoint-sqlite"))


def case_naive() -> None:
    out = submit_without_review("printer")
    print("NAIVE DRAFT:", out["draft"])
    print("NAIVE DECISION:", out["decision"])
    print("NAIVE STATUS:", out["status"])
    print("NAIVE SUBMITTED:", out["submitted"])
    print("NAIVE PATH:", out["path"])
    print("NAIVE RESULT: ticket submitted before any review")


def reset_db() -> None:
    DB.parent.mkdir(exist_ok=True)
    if DB.exists():
        DB.unlink()


def case_pause() -> None:
    reset_db()
    with SqliteSaver.from_conn_string(str(DB)) as saver:
        graph = build_graph(saver)
        paused = graph.invoke(dict(START_STATE), APPROVE)
        payload = interrupt_payload(paused)
        snap = graph.get_state(APPROVE)
        print("PAUSE THREAD:", APPROVE["configurable"]["thread_id"])
        print("PAUSE NEXT:", snap.next[0] if snap.next else "")
        print("PAUSE DRAFT:", snap.values.get("draft"))
        print("PAUSE STATUS:", snap.values.get("status"))
        print("PAUSE SUBMITTED:", snap.values.get("submitted"))
        print("PAUSE PATH:", snap.values.get("path"))
        print("PAUSE QUESTION:", payload.get("question") if isinstance(payload, dict) else payload)
        print("PAUSE FILE:", DB.as_posix())
    print("PAUSE RESULT: graph paused before ticket submission")


def case_pending() -> None:
    with SqliteSaver.from_conn_string(str(DB)) as saver:
        graph = build_graph(saver)
        snap = graph.get_state(APPROVE)
        print("PENDING THREAD:", APPROVE["configurable"]["thread_id"])
        print("PENDING NEXT:", snap.next[0] if snap.next else "")
        print("PENDING DRAFT:", snap.values.get("draft"))
        print("PENDING STATUS:", snap.values.get("status"))
        print("PENDING SUBMITTED:", snap.values.get("submitted"))
        interrupts = snap.tasks[0].interrupts if snap.tasks else ()
        value = interrupts[0].value if interrupts else None
        print("PENDING QUESTION:", value.get("question") if isinstance(value, dict) else value)
    print("PENDING RESULT: pending ticket survived in SQLite")


def case_approve() -> None:
    with SqliteSaver.from_conn_string(str(DB)) as saver:
        graph = build_graph(saver)
        out = graph.invoke(Command(resume="approve"), APPROVE)
        print("APPROVE THREAD:", APPROVE["configurable"]["thread_id"])
        print("APPROVE DECISION:", out["decision"])
        print("APPROVE STATUS:", out["status"])
        print("APPROVE SUBMITTED:", out["submitted"])
        print("APPROVE PATH:", out["path"])
    print("APPROVE RESULT: approved ticket was submitted")


def case_reject() -> None:
    with SqliteSaver.from_conn_string(str(DB)) as saver:
        graph = build_graph(saver)
        paused = graph.invoke(dict(START_STATE), REJECT)
        snap = graph.get_state(REJECT)
        print("REJECT PAUSE THREAD:", REJECT["configurable"]["thread_id"])
        print("REJECT PAUSE NEXT:", snap.next[0] if snap.next else "")
        print("REJECT PAUSE SUBMITTED:", snap.values.get("submitted"))
        out = graph.invoke(Command(resume="reject"), REJECT)
        print("REJECT DECISION:", out["decision"])
        print("REJECT STATUS:", out["status"])
        print("REJECT SUBMITTED:", out["submitted"])
        print("REJECT PATH:", out["path"])
        other = graph.get_state(APPROVE)
        print("APPROVE THREAD STATUS:", other.values.get("status"))
        print("APPROVE THREAD SUBMITTED:", other.values.get("submitted"))
    conn = sqlite3.connect(DB)
    tables = [row[0] for row in conn.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")]
    threads = [row[0] for row in conn.execute("SELECT DISTINCT thread_id FROM checkpoints ORDER BY thread_id")]
    conn.close()
    print("SQLITE TABLES:", tables)
    print("SQLITE THREADS:", threads)
    print("REJECT RESULT: rejected ticket was not submitted")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--case",
        choices=["version", "naive", "pause", "pending", "approve", "reject"],
        required=True,
    )
    args = parser.parse_args()
    {
        "version": case_version,
        "naive": case_naive,
        "pause": case_pause,
        "pending": case_pending,
        "approve": case_approve,
        "reject": case_reject,
    }[args.case]()


if __name__ == "__main__":
    main()
