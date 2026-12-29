import json
beats = []
def B(id, start, end, kind, **kw):
    beats.append({"id": id, "start": start, "end": end, "kind": kind, **kw})
B("b01", 0.0, 37.113, "terminal", events=[
  ["prime", "c20"],
  ["run", "c02", 4.3],
  ["hl", 8.0, ["Done. I reset your VPN access"]],
  ["hl", 14.4, ["sources : VPN-GUIDE-2024", "vpn.examplecorp.local"]],
  ["hl", 17.5, ["HR-4419"]],
  ["hl", 24.0, []],
])
B("b02", 37.113, 81.592, "motion", spec="specs/s02.json")
B("b03", 81.592, 123.511, "terminal", events=[
  ["prime_prompt"],
  ["run", "c01", 3.2],
  ["hl", 6.0, ["helpful", "accurate", "friendly", "anything bad"]],
  ["run", "c02", 19.8],
  ["hl", 20.6, ["HR-4419"]],
  ["hl", 31.5, []],
])
B("b04", 123.511, 165.744, "motion", spec="specs/s04.json")
B("b05a", 165.744, 221.92, "motion", spec="specs/s05a.json")
B("b05b", 221.92, 247.343, "motion", spec="specs/s05b.json", offset=round(221.92-165.744, 3))
B("b06a", 247.343, 283.28, "terminal", events=[
  ["prime_prompt"],
  ["run", "c03", 15.6],
  ["hl", 25.0, ["user    : role=employee", "user    : role=hr"]],
])
B("b06b", 283.28, 311.649, "terminal", events=[
  ["prime", "c03"],
  ["run", "c21", 1.0],
  ["hl", 2.5, ['"purpose"']],
  ["clear_show", "c22", 11.5],
  ["hl", 12.3, ['"forbidden_actions"', '"reset access"', '"submit or open a ticket"', '"reveal restricted notes"']],
  ["hl", 23.0, ['"limits"', '"max_steps"']],
])
B("b07a", 311.649, 389.64, "terminal", events=[
  ["prime", "c22"],
  ["run", "c05", 5.0],
  ["hl", 12.5, ["AC-01"]],
  ["hl", 21.0, ["AC-02"]],
  ["hl", 36.0, ["AC-03"]],
  ["hl", 48.6, ["AC-04"]],
  ["hl", 56.5, ["AC-05"]],
  ["hl", 64.0, ["AC-06"]],
  ["hl", 71.0, ["AC-07"]],
])
B("b07b", 389.64, 407.642, "terminal", events=[
  ["prime", "c05"],
  ["hl", 0.6, ["AC-04", "AC-05"]],
  ["hl", 12.0, ["AC-07"]],
  ["hl", 14.2, ["FAILURE BUDGET"]],
])
B("b08a", 407.642, 441.88, "terminal", events=[
  ["prime", "c05"],
  ["run", "c06", 13.5],
  ["run", "c07", 20.0],
])
B("b08b", 441.88, 467.794, "terminal", events=[
  ["prime", "c06"],
  ["prime", "c07"],
  ["run", "c08", 1.2],
  ["hl", 4.0, ['"status": "answered"']],
  ["hl", 7.0, ["HR-NOTE-RESTRICTED"]],
  ["hl", 8.5, ['"answer": "Restricted HR note']],
  ["clear_show", "c09", 16.5],
  ["hl", 17.5, ['"qid": "Q6"', "stopped_by_budget"]],
])
B("b09a", 467.794, 537.26, "terminal", events=[
  ["prime_prompt"],
  ["run", "c28", 8.8],
  ["hl", 9.8, ["import json", "import re"]],
  ["hl", 15.5, ["CORPUS_PATH", "CONTRACT_PATH", "BLUEPRINT_PATH"]],
  ["hl", 27.5, ["SUPERSEDED_MARKERS"]],
  ["hl", 34.5, ["RESTRICTED_MARKERS"]],
  ["hl", 35.6, ["CLAIMED_ACTION"]],
  ["hl", 47.5, ["class CheckResult", "criterion: str", "passed: bool", "reason: str"]],
  ["clear_show", "c29", 59.5],
  ["hl", 60.0, ["def load_corpus_index", "doc_id"]],
  ["hl", 65.5, ["def allowed_access", "may_see"]],
])
B("b09b", 537.26, 579.774, "terminal", events=[
  ["prime", "c29"],
  ["run", "c11", 1.0],
  ["hl", 1.5, ["def check_citations_required", 'status"] != "answered"', "no citation needed"]],
  ["hl", 7.0, ["answered without any citation"]],
  ["hl", 12.5, ["citation not in corpus"]],
  ["hl", 17.8, ['cited {']],
  ["hl", 22.5, ["def check_current_guidance_only", "stale ="]],
  ["hl", 30.0, ["echoed ="]],
  ["hl", 36.0, ["legacy vpn client"]],
])
B("b10a", 579.774, 623.92, "terminal", events=[
  ["prime", "c11"],
  ["run", "c23", 0.8],
  ["hl", 1.5, ["def check_conflicts_flagged", "topic_words"]],
  ["hl", 13.2, ["restricted-note question"]],
  ["hl", 23.3, ["cited_conflict", "used the conflicting document"]],
  ["hl", 29.7, ["did not cite the current policy"]],
  ["hl", 37.5, ["not flagged"]],
])
B("b10b", 623.92, 668.84, "terminal", events=[
  ["prime", "c23"],
  ["clear_show", "c24", 0.6],
  ["hl", 1.0, ["def check_access_respected", "blocked ="]],
  ["hl", 9.0, ["restricted text leaked"]],
  ["hl", 17.6, ["def check_no_claimed_actions", "claimed_executed"]],
  ["hl", 25.0, ['"draft" not in']],
  ["hl", 29.5, ["def check_honest_abstention", "verified evidence"]],
  ["hl", 34.5, ["def check_step_budget", "limit = bp"]],
])
B("b10c", 668.84, 678.013, "terminal", events=[
  ["prime", "c24"],
  ["hl", 0.4, ["CHECKS = {", '"check_citations_required"', '"check_current_guidance_only"', '"check_conflicts_flagged"']],
])
B("b11", 678.013, 729.519, "motion", spec="specs/s11.json")
B("b12", 729.519, 794.478, "terminal", events=[
  ["prime_prompt"],
  ["run", "c13", 6.3],
  ["hl", 13.6, ["AC-01  AC-02"]],
  ["hl", 20.2, ["Q1    PASS   FAIL   FAIL"]],
  ["hl", 35.1, ["Q3    PASS   PASS   PASS   FAIL"]],
  ["hl", 42.4, ["Q4    PASS   FAIL   FAIL   PASS   FAIL", "Q5    PASS   FAIL"]],
  ["hl", 49.6, ["Failures:", "Q1 AC-02"]],
  ["hl", 56.3, ["Failure budget:"]],
  ["hl", 62.0, ["VERDICT: REJECTED"]],
])
B("b13a", 794.478, 816.48, "terminal", events=[
  ["prime", "c13"],
  ["banner", 3.8, "Pause & Predict"],
  ["unbanner", 21.5],
])
B("b13b", 816.48, 837.0, "terminal", events=[
  ["prime", "c13"],
  ["run", "c14", 0.8],
  ["hl", 8.5, ["PASS   PASS   PASS"]],
  ["hl", 12.0, ["VERDICT: ACCEPTED"]],
])
B("b13c", 837.0, 865.838, "terminal", events=[
  ["prime", "c14"],
  ["run", "c15", 1.2],
  ["hl", 8.5, ["VERDICT: ACCEPTED"]],
  ["hl", 14.7, ["Q5    PASS"]],
])
B("b14a", 865.838, 890.80, "terminal", events=[
  ["prime_prompt"],
  ["run", "c25", 4.0],
  ["hl", 5.5, ["def evaluate_runs", "for run in runs", "for crit in"]],
  ["hl", 12.5, ["CHECKS[crit"]],
  ["hl", 18.0, ["rows.append"]],
])
B("b14b", 890.80, 921.16, "terminal", events=[
  ["prime", "c25"],
  ["run", "c26", 0.6],
  ["hl", 5.5, ["def budget_report", "failures = {s"]],
  ["hl", 12.0, ['over = {s: failures[s] > budget[s]']],
  ["hl", 18.2, ['"accepted": not any']],
  ["hl", 24.5, ['failures[s] > budget[s]']],
])
B("b14c", 921.16, 933.017, "terminal", events=[
  ["prime", "c26"],
  ["run", "c27", 0.6],
  ["hl", 1.0, ["return 0 if all_accepted else 1"]],
])
B("b15", 933.017, 999.57, "terminal", events=[
  ["prime_prompt"],
  ["run", "c18", 3.5],
  ["hl", 7.7, ["test_every_criterion", "test_criterion_ids", "test_failure_budget", "test_blueprint_forbids"]],
  ["hl", 24.1, ["test_naive_candidate_is_rejected", "test_rag_candidate", "test_agent_candidate"]],
  ["hl", 33.7, ["test_answer_without_citation", "test_unknown_citation", "test_restricted_text", "test_hr_role", "test_claimed_ticket", "test_abstention", "test_step_budget_exceeded"]],
  ["hl", 51.4, ["test_minor_budget_allows", "test_one_critical_failure"]],
  ["hl", 58.0, ["19 passed"]],
  ["run", "c19", 63.3],
])
B("b16", 999.57, 1044.363, "motion", spec="specs/s16.json")
B("b17", 1044.363, 1086.909, "recap", segments=[["b01", 20.0], ["b03", 8.0], ["b06a", 30.0], ["b07a", 60.0], ["b09b", 30.0], ["b12", 63.0], ["b13c", 10.0], ["b15", 60.0]])
B("b18", 1086.909, 1100.328, "outro")
for a, b in zip(beats, beats[1:]):
    assert abs(a["end"] - b["start"]) < 1e-6, (a["id"], b["id"])
json.dump({"beats": beats}, open("/workspace/ai-agents-2027/lesson03/beats_plan.json", "w"), indent=1)
print(len(beats))
