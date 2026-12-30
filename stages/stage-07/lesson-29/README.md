# Lesson 29: Stateful Workflows with LangGraph 1.3.x: Directed State Graphs, Nodes & Conditional Edges

This is the third lesson of Stage 7. Lesson 28 held a PydanticAI write until a reviewer approved or denied it. That decision happened outside the agent run. Lesson 29 keeps the help-desk state inside a LangGraph state graph and lets a conditional edge choose the next node.

A straight-line flow always takes the answer step. For the unknown topic `vpn`, the naive article is `not found`, the naive route is still `answer`, the naive answer is `answered: not found`, and the naive path is `lookup`, then `answer`.

The state graph:

1. Stores topic, article, route, answer, and path in `HelpDeskState`, a `TypedDict`.
2. Runs the `lookup` node, which writes the article and appends `lookup` to the path.
3. Uses `route_after_lookup` to return `missing` when the article is `not found`, and `answer` otherwise.
4. Calls `add_conditional_edges` from `lookup` to `answer` or `missing`.
5. Connects both branches to `END`, compiles the graph, and runs it with `invoke`.

The printer case ends with route `answer` and path `lookup`, then `answer`. The unknown case ends with route `missing` and path `lookup`, then `missing`.

The lab installs `langgraph==1.3.6` and stays offline. No model provider is called.

## Run

```bash
cd stages/stage-07/lesson-29
uv sync
uv run python -m helpdesk_graph.demo --case version
uv run python -m helpdesk_graph.demo --case naive
uv run python -m helpdesk_graph.demo --case printer
uv run python -m helpdesk_graph.demo --case unknown
uv run python -m helpdesk_graph.demo --case graph
uv run pytest -v
```

## Files

- `src/helpdesk_graph/naive.py` — straight-line flow that always takes the answer step
- `src/helpdesk_graph/knowledge.py` — offline printer and guest articles
- `src/helpdesk_graph/graph.py` — state, nodes, router, conditional edges, and compile
- `src/helpdesk_graph/demo.py` — version, naive, printer, unknown, and graph cases
- `tests/test_state_graph.py` — five deterministic offline tests
- `Lesson_29_Cheat_Sheet.pdf` — one-page cheat sheet

Course guide: [COMMANDS_AND_EXPLANATIONS.md](../../../COMMANDS_AND_EXPLANATIONS.md)
