# Lesson 39: Agent Trajectory & Tool/Argument Correctness in DeepEval (Plan Adherence)

This lesson continues Stage 9, Evaluation, Tracing & Reliability Engineering. It builds trajectory tests for tool choice and arguments.

Lesson 38 scored the answer text. This lesson scores the path the agent took: which tools it called, which arguments it passed, and whether that path followed the plan.

The lab is local, deterministic, and offline. DeepEval 4.3.7 compares tool names, input parameters, and order in code. ArgumentCorrectnessMetric and PlanAdherenceMetric call a local judge, `LocalJudge`, so no hosted model API is required.

The task is "Can I get a refund for order A-1042?" The plan is to look up order A-1042, then check the refund policy for order A-1042.

- `aligned`: lookup_order then check_refund_policy, both with order A-1042. Tool choice 1.0000. Tool arguments and order 1.0000. Argument correctness 1.0000. Plan adherence 1.0000.
- `wrong-tool`: lookup_order then cancel_order. Tool choice 0.5000. Argument correctness 1.0000, because both calls still use A-1042. Plan adherence 0.2500.
- `wrong-argument`: the expected tools in the expected order, but both calls use order A-9999. Tool choice 1.0000. Tool arguments and order 0.2500. Argument correctness 0.0000. Plan adherence 0.5000.
- `wrong-order`: check_refund_policy before lookup_order. Tool choice 1.0000, because order is not considered. Tool arguments and order 0.5000. Argument correctness 1.0000. Plan adherence 0.0000.

## Run

```bash
cd stages/stage-09/lesson-39
uv sync
uv run python -m trajectory_eval.demo --case trajectories
uv run python -m trajectory_eval.demo --case aligned
uv run python -m trajectory_eval.demo --case wrong-tool
uv run python -m trajectory_eval.demo --case wrong-argument
uv run python -m trajectory_eval.demo --case wrong-order
uv run pytest -q -p no:deepeval
```

## Files

- `data/trajectories.json` — the task, the plan, the expected tools, and four recorded trajectories
- `src/trajectory_eval/cases.py` — load a case and build a DeepEval test case with a trace
- `src/trajectory_eval/judge.py` — local deterministic judge
- `src/trajectory_eval/evaluate.py` — ToolCorrectnessMetric, ArgumentCorrectnessMetric, and PlanAdherenceMetric
- `src/trajectory_eval/demo.py` — printed scores
- `tests/test_trajectory_eval.py` — six pytest locks
