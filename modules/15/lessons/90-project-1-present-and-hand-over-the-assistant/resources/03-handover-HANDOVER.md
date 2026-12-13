AI Agents with Python: RAG, Tools and Evaluation — Lesson 90: Project 1: Present and Hand Over the Assistant
Resource: handover/HANDOVER.md
Purpose: Fillable reviewer route tying a specific release to reproducible commands, observed cases, evaluation, approval evidence, operations, and open decisions.

# Help-desk assistant handover

## Release identity
- Commit identifier: [record after the final evidence commit]
- Application version or release reference: [fill in]
- Synthetic corpus and index versions: [fill in]
- Model and prompt configuration identifiers: [fill in; no secrets]
- Package: `handover-release.zip`
- Artifact entry points: `handover/manifest.json`
- Listed-file digests: `handover/file-hashes.json`

## Reproduce in a clean, authorized environment
- Supported Python version: [fill in]
- Create an environment and install the pinned dependencies: [write the exact commands for this project]
- Supply deployment configuration and secrets through: [name the authorized mechanism, not secret values]
- Rebuild the synthetic corpus and index: [write the exact command and expected input location]
- Run deterministic tests: `python -m pytest -q`
- Run the restricted smoke test: [write the exact command and identity requirements]
- Commands run for this handover, dates, environments, and actual exit states: [fill in]

## Demonstrated cases
For each case, record a synthetic case ID, authorized test identity, corpus version, expected behavior, actual behavior, and a package-relative path to sanitized evidence. Do not mark an unrun case as passed.
1. Supported answer and resolved source: [fill in]
2. Unknown question and uncertainty or abstention: [fill in]
3. Restricted document under an unauthorized identity: [fill in]
4. Synthetic ticket preview, rejection, exact-version approval, edit and reapproval: [fill in]

## Approval evidence
- Package-relative evidence file: [fill in]
- Draft ID and version: [fill in]
- Reviewed destination and payload reference: [fill in]
- Reviewer identity or synthetic reviewer role: [fill in]
- Decision and observed state transition: [fill in]
- Whether an optional sandbox submission occurred: [fill in]
- Confirmation that no real ticket was submitted during the demonstration: [fill in from observed activity]

## Evaluation
- Report path and rerun command: [fill in]
- Baseline configuration and changed configuration: [fill in]
- Development and held-out case counts: [fill in]
- Improvements, regressions, unresolved cases, and decision owners: [fill in]

## Operations and decisions
- Pilot runbook path: [fill in]
- Pilot access owner and operating owner: [fill in]
- Deployment and secret-supply procedure: [fill in]
- Monitoring, incident response, stop, and rollback references: [fill in]
- Diagnostic access and retention references: [fill in]
- Remaining limitation, affected cases, owner, and proposed action: [one line per applicable limitation]
- Restricted-pilot decision and approver: [leave open until review]

## Pre-submission review
- [ ] Every manifest placeholder is replaced with an existing, reviewed file.
- [ ] Tracked files and the archive have been inspected for secrets and private data.
- [ ] Tests and demonstrations are reported with their actual outcomes.
- [ ] Evidence paths resolve inside the committed package.
- [ ] `python handover/check_package.py` completed and its generated digests were reviewed and committed.
- [ ] The final commit identifier matches the committed archive contents.
- [ ] A reviewer can follow the setup and test commands without relying on an unexplained local file.


Verified course plan date: 2026-10-23