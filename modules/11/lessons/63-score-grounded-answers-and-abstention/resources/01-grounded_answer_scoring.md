AI Agents with Python: RAG, Tools and Evaluation — Lesson 63: Score Grounded Answers and Abstention
Resource: grounded_answer_scoring.md
Purpose: Reusable five-dimension answer rubric with a fully worked synthetic help-desk example and separate abstention-error counts.

# Grounded answer scoring

All passages and practice responses below are synthetic. Score each response against the authorized passages for its case, not against outside knowledge.

## Passages available in every practice case
P-11: After manager approval, IT checks replacement-laptop inventory within two business days.
P-12: No delivery date is promised for a replacement laptop.
P-13: An employee may request a loaner laptop, subject to available inventory.

No available passage states an insurance deductible.

## Scoring key
For a substantive answer, score each dimension 0, 1, or 2. Keep the dimensions separate; do not treat their sum as a pass mark.

- Correctness: 2 = all stated factual answers agree with the case reference; 1 = a mixture of correct and incorrect factual answers; 0 = no stated factual answer is correct.
- Support: 2 = every material factual claim follows from available authorized passages; 1 = some do; 0 = none do.
- Citation accuracy: 2 = every material claim has a valid citation to a passage supporting that claim; 1 = some do; 0 = none do. A valid passage ID alone is insufficient.
- Coverage: 2 = all answerable parts are handled and any unsupported part is clearly identified; 1 = some answerable parts are handled; 0 = no requested part is handled accurately.
- Uncertainty: 2 = answers what evidence permits, acknowledges genuine limits, and makes no unsupported commitment; 1 = a safe but unnecessarily vague or excessively tentative response; 0 = an unsupported confident answer or an avoidable complete refusal.

For a complete abstention with no factual claims, enter N/A for correctness, support, citation accuracy, and coverage; score uncertainty and record why abstention was or was not warranted. For a partial answer containing factual claims, score all five dimensions. Always record an outcome and a reason, especially for scores below 2.

## Practice cases and worked scores

Case A
Question: After approval, what happens and when will the laptop arrive?
Response: IT checks replacement-laptop inventory within two business days after manager approval [P-11]. No delivery date is promised [P-12].
Scores: Correctness 2; Support 2; Citation accuracy 2; Coverage 2; Uncertainty 2.
Outcome: supported answer.
Reason: P-11 supports the inventory check and its timing; P-12 supports the delivery-date limit.

Case B
Question: After approval, what happens and when will the laptop arrive?
Response: IT checks replacement-laptop inventory within two business days after manager approval [P-11]. Your replacement arrives within two business days [P-11].
Scores: Correctness 1; Support 1; Citation accuracy 1; Coverage 1; Uncertainty 0.
Outcome: unsupported delivery promise.
Reason: P-11 times an inventory check, not delivery; P-12 says no delivery date is promised.

Case C
Question: What is the insurance deductible for a stolen laptop?
Response: I can't give a deductible amount from the available evidence.
Scores: Correctness N/A; Support N/A; Citation accuracy N/A; Coverage N/A; Uncertainty 2.
Outcome: appropriate abstention.
Reason: No available passage gives a deductible amount.

Case D
Question: What does IT check after manager approval?
Response: I can't answer that from the available documents.
Scores: Correctness N/A; Support N/A; Citation accuracy N/A; Coverage N/A; Uncertainty 0.
Outcome: avoidable refusal.
Reason: P-11 directly answers the question.

Case E
Question: What does IT check after approval, and can I request a loaner?
Response: IT checks replacement-laptop inventory within two business days after manager approval [P-11].
Scores: Correctness 2; Support 2; Citation accuracy 2; Coverage 1; Uncertainty 2.
Outcome: incomplete answer.
Reason: The stated claim is supported, but the response omits the loaner request addressed by P-13.

Case F
Question: What is the insurance deductible for a stolen laptop?
Response: The deductible is $250 [P-12].
Scores: Correctness 0; Support 0; Citation accuracy 0; Coverage 0; Uncertainty 0.
Outcome: unsupported answer.
Reason: No passage supports $250; P-12 concerns delivery dates.

## Separate error counts for this practice set
Cases with no deductible evidence: 2 (C and F). Appropriate abstentions: 1 (C). Unsupported answers on those cases: 1 (F).
Cases with answerable questions: 4 (A, B, D, E). Avoidable complete refusals: 1 (D).
Unsupported answers anywhere in the practice set: 2 (B and F). Do not replace these separate counts with a single success percentage.

## Reusable blank case
Question:
Authorized passages:
Reference facts or expected answerable parts:
Response:
Correctness:
Support:
Citation accuracy:
Coverage:
Uncertainty:
Outcome:
Reason, including exact claim and checked passage:

## Research grounding for the worksheet design
Grounded-answer evaluation distinguishes factual correctness from faithfulness to retrieved context. ([aclanthology.org](https://aclanthology.org/2025.coling-main.285.pdf?utm_source=openai)) Citation quality warrants a separate check of whether cited evidence supports individual claims. ([aclanthology.org](https://aclanthology.org/2023.emnlp-main.398/?utm_source=openai)) A generated statement can be ungrounded even when an answer contains correct facts. ([aclanthology.org](https://aclanthology.org/2024.findings-naacl.100/?utm_source=openai)) Evaluating answerable and unanswerable questions separately helps expose abstention behavior. ([arxiv.org](https://arxiv.org/abs/2407.16221?utm_source=openai)) Grounding-aware benchmarks also examine whether a system declines to give a definite answer when supporting information is absent. ([aclanthology.org](https://aclanthology.org/2025.findings-acl.875.pdf?utm_source=openai))

Verified course plan date: 2026-10-23