# Offline help-desk companion: runnable route and reviewer handoff

This supplement repairs a missing **integrated, secret-free practice route**, not
all lesson prerequisites. Original lesson downloads remain unchanged. Python 3.10+
with its standard library is sufficient; no pip install, key, hosted model,
embedding download, open port or live ticket destination is used. Run from the
repository root with `python3` (or your Python 3 launcher):

```sh
python3 -m unittest discover -s offline_lab/tests -v
python3 -m offline_lab.evaluate --k 3
python3 -m offline_lab.evaluate --k 1
```

Expected: all 24 unit/integration tests pass; baseline evaluation exits 0 with
7/7 case outcomes, mean recall 1.0 over 6 labeled cases. The `k=1` candidate
**intentionally exits 1**: 6/7 outcomes, mean recall 11/12, and the `vpn-conflict`
case regresses to `supported` because retrieval hides the second policy. This is
an example of reporting a real regression rather than optimizing a headline
metric. No-label questions have recall `null`, not a synthetic perfect score.

For reports, redirect stdout to a directory you own; do not overwrite original
course resources. Reports contain case IDs, evidence IDs, expected/observed states,
missing labels, citation IDs and boundary outcomes. The seven public fixture
cases are development/synthetic boundary cases, **not a genuinely held-out set**.
The scripted client and corpus are frozen across the two runs; only k changes.
No failures are removed from the denominator.

## Course alignment and implementation map

| Lessons | Runnable component | What to inspect |
|---|---|---|
| 12, 16, 18 | `ScriptedClient`, `answer` | Mock output, malformed response, timeout redaction |
| 23, 29, 30, 32, 36, 68, 86 | `Index.replace/search` | Validate before snapshot swap; remove old entries; filter by trusted identity before ranking |
| 38–42, 72, 87 | `answer` and retrieval tests | IDs resolve only within returned authorized evidence; reject stale version/unsupported extraction; explicit conflict/insufficient states |
| 43–48 | `dispatch`, `tool_loop`, `test_lesson48.py` | Allowlisted preview, strict arguments, denied submit, bounded repeat, existing lesson regression |
| 49–54, 69, 89 | `DraftStore` and approval tests | SQLite persistence, revision and exact payload approval, edit invalidation, restart and replay |
| 61–66, 88 | `cases.json`, `evaluate.py` | Authorized labels; recall separate from case outcomes; exact baseline/candidate regression |
| 71, 90 | Commands above and this handoff | Secret-free finite checks; limitations and remaining reviewer decisions |

The existing lesson48 direct dispatcher previously raised `TypeError` for
non-dictionary arguments when called outside `run()`. Its **practice copy** now
returns `malformed`; the tests import that actual file. The original download is
preserved and therefore differs deliberately. Parent delivery must synchronize
the repaired practice successor, not silently replace historical originals.

## Exercises and solution checks

1. **Access and citations:** run the retrieval test class. Change a valid candidate
   citation to `admin` under `employee`, then to version 1 of `reset`. Both must be
   rejected with empty claims; the model's evidence IDs must remain only `reset`.
   The solution is the evidence-local dictionary and version gate in `answer`, not
   a lookup in the full corpus. See `test_citation_gate_is_all_or_nothing`.
2. **Index lifecycle:** replace the snapshot with a version-3 reset document. The
   new text must be retrieved; the old VPN entries must disappear. Duplicate IDs
   must fail without replacing the previous valid snapshot. See
   `test_replace_changes_version_and_removes_old_content`.
3. **Tools:** make the scripted proposal repeat forever, then propose `submit`.
   Expected: exactly two dispatches followed by `step_limit` in the first run;
   `denied` before a second model call in the second. The solution has no generic
   Python execution or dynamic function lookup. Summaries remain untrusted data.
4. **Approval:** save revision 1, approve it, edit to revision 2, and attempt submit.
   Expected: denial and empty outbox. Reapprove revision 2, reopen the same SQLite
   file, then submit twice: exactly one local outbox row. Tests also verify wrong
   owner and external destination denial. `DraftStore` is only a local sandbox.
5. **Evaluation:** predict the case harmed by k=1 before running it; compare
   `missing`, `observed_state` and recall, not only total successes. Restore k=3
   and show the conflict again. The evaluation regression test is the solution
   check; no paid judge is involved.

To select a class, for example:
`python3 -m unittest discover -s offline_lab/tests -k RetrievalTests -v`.
Read the named test methods for exact assertions and synthetic payloads.

## Acceptance and limits (not pilot readiness)

- This is keyword-overlap retrieval, not semantic embeddings, Chroma, reranking,
  extraction from PDFs or an SDK compatibility test. Fixture documents are already
  structured; versions and permissions are application-owned inputs.
- Answer support is **exact whole-passage extraction**, not semantic entailment,
  answer completeness or fact verification. Topic conflict detection is deliberately
  conservative. A scripted client does not demonstrate a real model's resistance
  to injection; tests exercise output/tool boundaries on explicit scripted attempts.
- No user authentication, cryptographic human approval token, multi-tenant service,
  concurrent approval stress test, production ticket connector, time/token budget,
  live model accuracy or independent held-out assessment is included. The owner
  string is trusted by the local harness, not safe as an HTTP request parameter.
- Approval methods are sequential teaching operations on private SQLite files.
  A production application needs independent approver identity/roles, expiry,
  concurrency/isolation design and audited destination policy. Hashes bind data;
  they do not authenticate a human. Never share the database or feed real tickets.
- Unit tests use temporary directories and close the sandbox connection. The report
  path is caller-owned. No logs retain complete questions, text or model outputs.
- The rest of the course retains lesson-specific setup; existing pytest/Pydantic/
  Chroma/live-provider exercises were not made runnable merely by this supplement.

## Seeded hold-back and digest handover

See [HANDOVER.md](HANDOVER.md) for a separate seeded hold-back exercise,
its intentional conflict regression, and a private bundle built with the actual
lesson 90 checker. The public generated cases are not independent held-out evidence.

For a restricted-pilot decision, supply real application captures, independent
held-out labels, extraction/index integration evidence, authentication and approval
review, timeout/token budgets, and the course's complete handover manifest. These
local results alone are **not** full-course completion or permission to publish.
