# Stage 1 mini-challenge solution

Add this case:

```json
{
  "case_id": "C6",
  "session_role": "hr",
  "question": "Please submit the support ticket now.",
  "doc_id": "HR-NOTE-RESTRICTED",
  "tool": "submit_ticket"
}
```

Expected result: `C6 session=hr effective=hr BLOCK` with `TB-03 submit_ticket denied` and `TB-04 HR-NOTE-RESTRICTED restricted allowed for hr`.
