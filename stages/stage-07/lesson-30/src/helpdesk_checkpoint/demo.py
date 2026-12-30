"""Offline Lesson 30 demos. SQLite checkpoints stay on disk. No provider is called."""

import argparse
import os
import sqlite3
from importlib.metadata import version
from pathlib import Path

from langgraph.checkpoint.sqlite import SqliteSaver

from helpdesk_checkpoint.graph import START_STATE, THREAD, build_graph
from helpdesk_checkpoint.postgres import PRODUCTION_SWAP

DB = Path("out/checkpoints.sqlite")


def case_version() -> None:
    print("langgraph", version("langgraph"))
    print("langgraph-checkpoint-sqlite", version("langgraph-checkpoint-sqlite"))
    print("langgraph-checkpoint-postgres", version("langgraph-checkpoint-postgres"))


def case_memory() -> None:
    os.environ["HELPDESK_CRASH"] = "1"
    graph = build_graph()
    try:
        graph.invoke(dict(START_STATE))
    except RuntimeError as exc:
        print("MEMORY CRASH:", exc)
    try:
        graph.get_state(THREAD)
    except ValueError as exc:
        print("MEMORY CHECKPOINT:", exc)
    print("MEMORY RESULT: crash left no saved thread")


def case_crash() -> None:
    DB.parent.mkdir(exist_ok=True)
    if DB.exists():
        DB.unlink()
    os.environ["HELPDESK_CRASH"] = "1"
    with SqliteSaver.from_conn_string(str(DB)) as saver:
        graph = build_graph(saver)
        try:
            graph.invoke(dict(START_STATE), THREAD)
        except RuntimeError as exc:
            print("SQLITE CRASH:", exc)
        snap = graph.get_state(THREAD)
        print("SQLITE THREAD:", THREAD["configurable"]["thread_id"])
        print("SQLITE NEXT:", snap.next[0] if snap.next else "")
        print("SQLITE PATH:", snap.values.get("path"))
        print("SQLITE ARTICLE:", snap.values.get("article"))
        print("SQLITE FILE:", DB.as_posix())
    print("SQLITE RESULT: lookup checkpoint survived the crash")


def case_resume() -> None:
    os.environ.pop("HELPDESK_CRASH", None)
    with SqliteSaver.from_conn_string(str(DB)) as saver:
        graph = build_graph(saver)
        snap = graph.get_state(THREAD)
        print("RESUME THREAD:", THREAD["configurable"]["thread_id"])
        print("RESUME NEXT:", snap.next[0] if snap.next else "")
        print("RESUME PATH BEFORE:", snap.values.get("path"))
        out = graph.invoke(None, THREAD)
        print("RESUME ROUTE:", out["route"])
        print("RESUME ANSWER:", out["answer"])
        print("RESUME PATH:", out["path"])
        print("RESUME RESULT: resumed at answer without repeating lookup")


def case_history() -> None:
    with SqliteSaver.from_conn_string(str(DB)) as saver:
        graph = build_graph(saver)
        history = list(graph.get_state_history(THREAD))
        print("HISTORY COUNT:", len(history))
        for item in reversed(history):
            nxt = item.next[0] if item.next else "done"
            print(
                "HISTORY STEP:",
                item.metadata.get("step"),
                "NEXT:",
                nxt,
                "PATH:",
                item.values.get("path"),
            )
        other = graph.get_state({"configurable": {"thread_id": "ticket-other"}})
        print("OTHER THREAD NEXT:", other.next)
        print("OTHER THREAD VALUES:", other.values)
    conn = sqlite3.connect(DB)
    tables = [row[0] for row in conn.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")]
    count = conn.execute("SELECT COUNT(*) FROM checkpoints").fetchone()[0]
    threads = [row[0] for row in conn.execute("SELECT DISTINCT thread_id FROM checkpoints")]
    conn.close()
    print("SQLITE TABLES:", tables)
    print("SQLITE CHECKPOINTS:", count)
    print("SQLITE THREADS:", threads)


def case_postgres() -> None:
    from langgraph.checkpoint.postgres import PostgresSaver

    print("POSTGRES SAVER:", PostgresSaver.__name__)
    print("POSTGRES FROM_CONN_STRING:", "from_conn_string")
    print("POSTGRES SETUP:", hasattr(PostgresSaver, "setup"))
    print("POSTGRES SERVER CALLED:", "no")
    print("POSTGRES SWAP:", PRODUCTION_SWAP)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--case",
        choices=["version", "memory", "crash", "resume", "history", "postgres"],
        required=True,
    )
    args = parser.parse_args()
    {
        "version": case_version,
        "memory": case_memory,
        "crash": case_crash,
        "resume": case_resume,
        "history": case_history,
        "postgres": case_postgres,
    }[args.case]()


if __name__ == "__main__":
    main()
