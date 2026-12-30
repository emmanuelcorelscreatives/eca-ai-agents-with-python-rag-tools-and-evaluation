# Lesson 38: Answer Evaluation in pytest with DeepEval (Faithfulness & Answer Relevancy)

This lesson continues Stage 9, Evaluation, Tracing & Reliability Engineering. It builds DeepEval answer tests in pytest.

Lesson 37 scored whether the right documents were retrieved. This lesson scores the answer itself.

Faithfulness compares claims in the answer with the retrieval context. Answer relevancy compares statements in the answer with the question.

The lab is local, deterministic, and offline. DeepEval 4.3.7 calls a local judge, `LocalJudge`, so no hosted model API is required.

Four cases ask "What is the refund window?" against the context "Refunds are available within 30 days of purchase."

- `grounded`: the answer repeats 30 days. Faithfulness 1.0000. Answer relevancy 1.0000.
- `invented-window`: the answer says 90 days. Faithfulness 0.0000. Answer relevancy 1.0000.
- `off-topic`: the answer says the office cafeteria serves lunch at noon. Both scores are 0.0000.
- `mixed`: the answer keeps the 30 day sentence and adds the cafeteria sentence. Both scores are 0.5000, and both fail the 0.75 threshold.

## Run

```bash
cd stages/stage-09/lesson-38
uv sync
uv run python -m answer_eval.demo --case answers
uv run python -m answer_eval.demo --case invented-window
uv run python -m answer_eval.demo --case grounded
uv run python -m answer_eval.demo --case off-topic
uv run python -m answer_eval.demo --case mixed
uv run pytest -q
```

## Files

- `data/answers.json` — four labeled answer cases
- `src/answer_eval/cases.py` — load a case and build a DeepEval test case
- `src/answer_eval/judge.py` — local deterministic judge
- `src/answer_eval/evaluate.py` — FaithfulnessMetric and AnswerRelevancyMetric
- `src/answer_eval/demo.py` — printed scores
- `tests/test_answer_eval.py` — six pytest locks
