from langgraph.graph import END, START

from helpdesk_graph.graph import graph, route_after_lookup, run_topic
from helpdesk_graph.naive import naive_flow


def test_naive_unknown_topic_still_takes_answer_step():
    state = naive_flow("vpn")
    assert state["article"] == "not found"
    assert state["route"] == "answer"
    assert state["path"] == ["lookup", "answer"]
    assert state["answer"] == "answered: not found"


def test_graph_routes_known_topic_to_answer():
    state = run_topic("printer")
    assert state["article"] == "The printer is offline until facilities replaces the toner."
    assert state["route"] == "answer"
    assert state["path"] == ["lookup", "answer"]
    assert state["answer"] == "answered: The printer is offline until facilities replaces the toner."


def test_graph_routes_unknown_topic_to_missing():
    state = run_topic("vpn")
    assert state["article"] == "not found"
    assert state["route"] == "missing"
    assert state["path"] == ["lookup", "missing"]
    assert state["answer"] == "no article for vpn"


def test_conditional_router_reads_the_article():
    assert route_after_lookup({"topic": "guest", "article": "guest article", "route": "", "answer": "", "path": []}) == "answer"
    assert route_after_lookup({"topic": "vpn", "article": "not found", "route": "", "answer": "", "path": []}) == "missing"


def test_compiled_graph_has_start_nodes_and_end():
    drawn = graph.get_graph()
    assert set(drawn.nodes) >= {START, "lookup", "answer", "missing", END}
    pairs = {(edge.source, edge.target) for edge in drawn.edges}
    assert (START, "lookup") in pairs
    assert ("lookup", "answer") in pairs
    assert ("lookup", "missing") in pairs
    assert ("answer", END) in pairs
    assert ("missing", END) in pairs
