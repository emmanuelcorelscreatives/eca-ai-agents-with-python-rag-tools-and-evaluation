"""Offline Lesson 29 demos. The graph runs locally and calls no provider."""

import argparse
from importlib.metadata import version

from helpdesk_graph.graph import graph, run_topic
from helpdesk_graph.naive import naive_flow


def show(label: str, state: dict) -> None:
    print(f"{label} TOPIC:", state["topic"])
    print(f"{label} ARTICLE:", state["article"])
    print(f"{label} ROUTE:", state["route"])
    print(f"{label} ANSWER:", state["answer"])
    print(f"{label} PATH:", state["path"])


def case_version() -> None:
    print("langgraph", version("langgraph"))


def case_naive() -> None:
    state = naive_flow("vpn")
    show("NAIVE", state)
    print("NAIVE RESULT: unknown topic still took the answer step")


def case_printer() -> None:
    state = run_topic("printer")
    show("GRAPH", state)
    print("GRAPH RESULT: printer took the answer step")


def case_unknown() -> None:
    state = run_topic("vpn")
    show("GRAPH", state)
    print("GRAPH RESULT: unknown topic took the missing step")


def case_graph() -> None:
    drawn = graph.get_graph()
    print("NODES:", sorted(drawn.nodes))
    edges = sorted((edge.source, edge.target, bool(edge.conditional)) for edge in drawn.edges)
    for source, target, conditional in edges:
        kind = "conditional" if conditional else "direct"
        print(f"EDGE: {source} -> {target} ({kind})")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--case", choices=["version", "naive", "printer", "unknown", "graph"], required=True)
    args = parser.parse_args()
    {
        "version": case_version,
        "naive": case_naive,
        "printer": case_printer,
        "unknown": case_unknown,
        "graph": case_graph,
    }[args.case]()


if __name__ == "__main__":
    main()
