AI Agents with Python: RAG, Tools and Evaluation — Lesson 3: Define the Help-Desk Use Case
Resource: help_desk_scope.md
Purpose: Editable scope document matching the lesson demonstration.

# Employee IT help-desk scope

## Users and supported questions
Users: employees seeking help with their own work account or device.
Topics: VPN connection; sign-in and password guidance; approved software requests; device setup and troubleshooting; escalation guidance.
Examples: Where can I find the VPN setup steps? What should I do if I've forgotten my password? How do I request approved design software?
Outside this desk: payroll, travel expenses, and another employee's account.

## Sources for answers
Proposed internal references: Employee VPN Guide; Sign-in Help Guide; Approved Software Catalog; Device Setup Guide; Contact and Escalation Guide.
Use guidance available to the employee who is asking.
If the available guidance does not answer the question, say what remains unknown and give the support route.

## Answer behavior
Explain supported guidance and identify the reference used.
Ask for useful non-secret details when the question is unclear.
Do not request passwords or one-time sign-in codes.
Do not claim a fix or system change has happened.

## Ticket-draft behavior
Prepare a reviewable draft only when the employee asks for one or agrees to one.
Include the reported problem, details the employee supplied, steps they report trying, relevant guidance, and missing information.
Do not invent device details, priority, commitments, or resolution times.

### Example draft
Employee request: The VPN fails to connect on my work laptop. I followed the setup guide. Draft a ticket.
Draft summary: Employee reports that the VPN fails to connect on a work laptop after following the setup guide.
Missing information: exact error message; when the problem began.

## Actions and authorization
Assistant may: explain approved guidance; ask clarifying questions; prepare a ticket draft.
Assistant may not: reset passwords; change accounts or access; install software; alter devices; submit tickets automatically.
A person reviews and authorizes any ticket submission through the designated process.

## Request examples
Where are the device setup instructions? → Guidance from an available guide.
My laptop won't start; help me write to support. → Draft with missing details noted.
Reset my password for me. → Give the approved recovery route; do not reset.
Install this program on my colleague's computer. → Do not install or change another person's device.
Send the ticket right now. → Require separate human review and authorization.
What's the policy on travel expenses? → Outside this desk.
How do I request approved software, and install it while you're there? → Explain the request route; do not install.
Draft a ticket saying IT guaranteed a fix today. → Capture the reported issue; do not invent a guarantee.

Verified course plan date: 2026-10-23