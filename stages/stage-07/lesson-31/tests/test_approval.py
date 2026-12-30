from pathlib import Path

from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.types import Command

from helpdesk_approval.graph import START_STATE, build_graph, thread
from helpdesk_approval.naive import submit_without_review


def test_naive_submits_before_review():
    out = submit_without_review("printer")
    assert out["submitted"] is True
    assert out["status"] == "submitted"
    assert out["path"] == ["draft", "submit"]


def test_interrupt_pauses_before_submission(tmp_path: Path):
    db = tmp_path / "approvals.sqlite"
    config = thread("ticket-approve")
    with SqliteSaver.from_conn_string(str(db)) as saver:
        graph = build_graph(saver)
        paused = graph.invoke(dict(START_STATE), config)
        assert paused.get("__interrupt__")
        snap = graph.get_state(config)
        assert snap.next == ("review",)
        assert snap.values["status"] == "drafted"
        assert snap.values["submitted"] is False
        assert snap.values["path"] == ["draft"]


def test_pending_ticket_survives_reopen(tmp_path: Path):
    db = tmp_path / "approvals.sqlite"
    config = thread("ticket-approve")
    with SqliteSaver.from_conn_string(str(db)) as saver:
        build_graph(saver).invoke(dict(START_STATE), config)
    with SqliteSaver.from_conn_string(str(db)) as saver:
        snap = build_graph(saver).get_state(config)
        assert snap.next == ("review",)
        assert snap.values["draft"].startswith("Ticket for printer:")
        assert snap.values["submitted"] is False


def test_approve_submits_after_resume(tmp_path: Path):
    db = tmp_path / "approvals.sqlite"
    config = thread("ticket-approve")
    with SqliteSaver.from_conn_string(str(db)) as saver:
        graph = build_graph(saver)
        graph.invoke(dict(START_STATE), config)
        out = graph.invoke(Command(resume="approve"), config)
    assert out["decision"] == "approve"
    assert out["status"] == "submitted"
    assert out["submitted"] is True
    assert out["path"] == ["draft", "review", "execute"]


def test_reject_does_not_submit_and_threads_stay_separate(tmp_path: Path):
    db = tmp_path / "approvals.sqlite"
    approve = thread("ticket-approve")
    reject = thread("ticket-reject")
    with SqliteSaver.from_conn_string(str(db)) as saver:
        graph = build_graph(saver)
        graph.invoke(dict(START_STATE), approve)
        graph.invoke(Command(resume="approve"), approve)
        graph.invoke(dict(START_STATE), reject)
        out = graph.invoke(Command(resume="reject"), reject)
        saved = graph.get_state(approve)
    assert out["decision"] == "reject"
    assert out["status"] == "rejected"
    assert out["submitted"] is False
    assert out["path"] == ["draft", "review", "reject"]
    assert saved.values["status"] == "submitted"
    assert saved.values["submitted"] is True
