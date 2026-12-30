import os
from pathlib import Path

from langgraph.checkpoint.sqlite import SqliteSaver

from helpdesk_checkpoint.demo import DB
from helpdesk_checkpoint.graph import START_STATE, THREAD, build_graph
from helpdesk_checkpoint.postgres import PRODUCTION_SWAP


def test_memory_crash_has_no_checkpointer():
    os.environ["HELPDESK_CRASH"] = "1"
    graph = build_graph()
    try:
        graph.invoke(dict(START_STATE))
        raise AssertionError("expected simulated crash")
    except RuntimeError as exc:
        assert str(exc) == "simulated crash after lookup"
    try:
        graph.get_state(THREAD)
        raise AssertionError("expected missing checkpointer")
    except ValueError as exc:
        assert "No checkpointer set" in str(exc)


def test_sqlite_crash_keeps_lookup_checkpoint(tmp_path, monkeypatch):
    db = tmp_path / "checkpoints.sqlite"
    monkeypatch.setattr("helpdesk_checkpoint.demo.DB", db)
    os.environ["HELPDESK_CRASH"] = "1"
    with SqliteSaver.from_conn_string(str(db)) as saver:
        graph = build_graph(saver)
        try:
            graph.invoke(dict(START_STATE), THREAD)
            raise AssertionError("expected simulated crash")
        except RuntimeError as exc:
            assert str(exc) == "simulated crash after lookup"
        snap = graph.get_state(THREAD)
        assert snap.next == ("answer",)
        assert snap.values["path"] == ["lookup"]
        assert snap.values["article"] == "The printer is offline until facilities replaces the toner."
    assert db.exists()


def test_resume_continues_from_saved_thread(tmp_path):
    db = tmp_path / "checkpoints.sqlite"
    os.environ["HELPDESK_CRASH"] = "1"
    with SqliteSaver.from_conn_string(str(db)) as saver:
        graph = build_graph(saver)
        try:
            graph.invoke(dict(START_STATE), THREAD)
        except RuntimeError:
            pass
    os.environ.pop("HELPDESK_CRASH", None)
    with SqliteSaver.from_conn_string(str(db)) as saver:
        graph = build_graph(saver)
        snap = graph.get_state(THREAD)
        assert snap.next == ("answer",)
        out = graph.invoke(None, THREAD)
        assert out["route"] == "answer"
        assert out["path"] == ["lookup", "answer"]
        assert out["answer"] == "answered: The printer is offline until facilities replaces the toner."
        other = graph.get_state({"configurable": {"thread_id": "ticket-other"}})
        assert other.next == ()
        assert other.values == {}


def test_history_records_lookup_then_answer(tmp_path):
    db = tmp_path / "checkpoints.sqlite"
    os.environ["HELPDESK_CRASH"] = "1"
    with SqliteSaver.from_conn_string(str(db)) as saver:
        graph = build_graph(saver)
        try:
            graph.invoke(dict(START_STATE), THREAD)
        except RuntimeError:
            pass
    os.environ.pop("HELPDESK_CRASH", None)
    with SqliteSaver.from_conn_string(str(db)) as saver:
        graph = build_graph(saver)
        graph.invoke(None, THREAD)
        paths = [item.values.get("path") for item in reversed(list(graph.get_state_history(THREAD)))]
        assert ["lookup"] in paths
        assert ["lookup", "answer"] in paths


def test_postgres_swap_keeps_the_same_checkpointer_contract():
    from langgraph.checkpoint.postgres import PostgresSaver

    assert hasattr(PostgresSaver, "from_conn_string")
    assert hasattr(PostgresSaver, "setup")
    assert "PostgresSaver.from_conn_string" in PRODUCTION_SWAP
    assert "thread_id" in PRODUCTION_SWAP
