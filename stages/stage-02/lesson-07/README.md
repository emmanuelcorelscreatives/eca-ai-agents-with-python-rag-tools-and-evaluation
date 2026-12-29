# Stage 2, Lesson 7: Strict Structured Outputs with Pydantic v2: Designing Answer, Citation & Ticket Schemas

**Course:** AI Agents with Python 2027: RAG, Tools & Evaluation
**Instructor:** Emmanuel Corels (Emmanuel Corels Academy)

Lesson 6 made the test double repeatable with recorded replay fixtures. This lesson checks the shape of the model output itself. A loose parser can accept JSON that has an answer-like field even when the citation is missing, the confidence is a word, or an extra field was added.

You build:

- **`naive/loose_parser.py`**: the failure-first parser that accepts incomplete JSON.
- **`Citation`**: source id, quote, and a span where `end` is greater than `start`.
- **`Answer`**: text, citations, confidence from 0 to 1, and an abstention rule.
- **`Ticket`**: ticket id `HD-0000`, category, priority, summary, and a nested answer.
- **`extra="forbid"`**: unexpected fields are rejected instead of ignored.
- **pytest checks** that run offline.

Cheat sheet: [Lesson_07_Cheat_Sheet.pdf](Lesson_07_Cheat_Sheet.pdf).
