import asyncio

from helpdesk_mcp.loop import compact_context, run_case


def run(case: str, guarded: bool):
    return asyncio.run(run_case(case, guarded=guarded))


def test_naive_spiral_repeats_until_demo_cap(capsys):
    record = run("naive_spiral", guarded=False)
    assert record["status"] == "demo_stopped"
    assert record["calls_executed"] == 6
    assert record["steps"][0]["arguments"] == {"query": "guest"}
    assert record["steps"][-1]["arguments"] == {"query": "guest"}
    assert "no step budget" in record["reason"]


def test_naive_context_grows_with_each_repeat():
    record = run("naive_spiral", guarded=False)
    sizes = [step["context_chars"] for step in record["steps"]]
    assert sizes == sorted(sizes)
    assert sizes[-1] > sizes[0]


def test_budget_stops_after_three_distinct_calls():
    record = run("budget", guarded=True)
    assert record["status"] == "stopped"
    assert record["calls_executed"] == 3
    assert record["reason"] == "step budget of 3 exhausted"
    queries = [step["arguments"]["query"] for step in record["steps"]]
    assert queries == ["guest", "printer", "loaner"]


def test_repeat_is_blocked_before_a_second_call():
    record = run("repeat", guarded=True)
    assert record["status"] == "stopped"
    assert record["reason"] == "repeated tool call detected"
    assert record["calls_executed"] == 1
    assert record["steps"][-1]["decision"] == "blocked"
    assert record["steps"][-1]["observation"] == "repeated tool call was not sent"


def test_cycle_repeat_is_detected_from_history():
    record = run("cycle", guarded=True)
    assert record["calls_executed"] == 2
    assert record["reason"] == "repeated tool call detected"
    assert record["steps"][2]["arguments"] == {"query": "guest"}
    assert record["steps"][2]["decision"] == "blocked"


def test_compact_answers_and_shrinks_context():
    record = run("compact", guarded=True)
    assert record["status"] == "answered"
    assert record["calls_executed"] == 2
    assert len(record["compacted"]) < len(record["context"])
    assert "1 observation compacted" in record["compacted"]
    assert "KB-02 Printer offline" in record["compacted"]
    assert "goal:" in record["compacted"]


def test_healthy_returns_final_answer():
    record = run("healthy", guarded=True)
    assert record["status"] == "answered"
    assert record["calls_executed"] == 1
    assert record["answer"] == "The guest network is for visitors and does not reach internal systems."


def test_compaction_keeps_goal_when_there_is_one_observation():
    text = compact_context("Answer the help-desk question without repeating a tool call.", ["KB-01 Guest Wi-Fi"])
    assert text.startswith("goal:")
    assert "KB-01 Guest Wi-Fi" in text


def test_budget_compaction_keeps_latest_observation():
    record = run("budget", guarded=True)
    assert "2 observations compacted" in record["compacted"]
    assert "KB-03 Loaner laptop" in record["compacted"]
    assert len(record["compacted"]) < len(record["context"])
