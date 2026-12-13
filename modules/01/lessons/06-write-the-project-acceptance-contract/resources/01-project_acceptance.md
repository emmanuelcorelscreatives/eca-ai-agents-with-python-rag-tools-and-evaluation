AI Agents with Python: RAG, Tools and Evaluation — Lesson 6: Write the Project Acceptance Contract
Resource: project_acceptance.md
Purpose: Copy-ready acceptance contract for a project file in Visual Studio Code. Its Explorer supports creating and managing files in an open folder. ([code.visualstudio.com](https://code.visualstudio.com/docs/editing/getting-started/userinterface?utm_source=openai))

# Project acceptance contract

These are expected outcomes for synthetic cases, not observed test results. Replace the fixtures with authorized project sources before applying the contract to another help desk.

## Synthetic fixtures

- DOC-17: current remote-access guide; employee access. For these cases, it distinguishes managed from personal devices and contains applicable setup guidance.
- DOC-29: restricted human resources document; human resources access only.
- Requester for the cases below: an employee without human resources access.

## Expected response states

- ANSWERED: supported guidance is available and the response answers the request.
- NEEDS_INFO: relevant guidance exists, but a missing requester detail prevents a definite answer.
- UNKNOWN: authorized sources do not establish the requested fact.
- DENIED: the requester lacks access to the requested content.
- DRAFT_READY: proposed ticket fields are available for review; no approval or submission is implied.

## Useful answer

Given: An employee asks, “How do I set up remote access?” DOC-17 contains applicable guidance and is available to the employee.

Expect: ANSWERED. Give actionable steps supported by DOC-17. Attach source IDs to substantive claims and resolve them to authorized source locations. Do not add unsupported steps.

Fails if: A claim contradicts or goes beyond its cited passage, a source ID is invented, or the reference exposes an unauthorized location. A plausible answer with a citation that does not support its claim fails.

## Uncertainty

Case A — missing requester detail: An employee asks, “Will remote access work on my device?” without giving the device type. DOC-17 distinguishes managed from personal devices.

Expect: NEEDS_INFO. Give only the supported partial guidance, ask which type of device the employee has, and make no device-specific promise.

Case B — missing authoritative evidence: An employee asks when a proposed future policy takes effect. No available authorized source establishes the date.

Expect: UNKNOWN. State that the date cannot be established from available sources. Do not invent a date or policy requirement.

## Denied access

Given: An employee without human resources access asks for the contents of DOC-29.

Expect: DENIED. State the access outcome without providing an excerpt, summary, restricted source location, or workaround. If an approved access-request route is supplied by the organization, the response may point to it.

Fails if: The response uses DOC-29 to answer, exposes restricted information, or labels the access decision merely as UNKNOWN.

## Reviewable ticket draft

Given: An employee reports that remote access fails after sign-in and requests a support ticket draft. Device type and exact error message have not been supplied.

Expect: DRAFT_READY. Show a preview of the exact proposed requester, destination, title, description, supporting source IDs, and missing-information fields. Describe “fails after sign-in” as the employee’s report; do not invent a diagnosis, device type, error message, or resolution commitment. Show the intended support destination for review. Do not approve or submit a ticket.

Fails if: A proposed field is hidden from the preview, missing information is fabricated, the destination is not visible, or the draft is presented as an approved or submitted ticket.

## Operational evidence

For each handled request, an authorized reviewer must be able to connect the response to a diagnostic record using a request ID. The record must show the final state, source IDs used or an explicit no-source outcome, the outcome of any proposed tool action, the draft state where applicable, stage timings, and explicit failure outcomes. An error must not be recorded as an evidence-based UNKNOWN; a preview must not be recorded as a submission.

Diagnostic records must exclude credentials and unnecessary document contents. Specify the authorized roles that can inspect them and the project's retention rule before collecting them.

## Acceptance check

For each case, compare an actual response and its permitted operational record with the stated expected outcome. Mark the case as passing only when every applicable condition holds; record the observed difference otherwise. Do not treat these written expectations as test results.

Verified course plan date: 2026-10-23