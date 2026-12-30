import json
beats = []
def B(id, start, end, kind, **kw):
    beats.append({"id": id, "start": start, "end": end, "kind": kind, **kw})

# Scene boundaries and split points are exact Whisper word starts.
B("b01a", 0.0, 26.16, "terminal", events=[["prime", "c03"], ["prime", "c01"]])
B("b01b", 26.16, 57.28, "terminal", events=[["prime", "c03"], ["prime", "c01"], ["run", "c02", 0.6]])
B("b02", 57.28, 121.2, "motion", spec="specs/s02.json")
B("b03a", 121.2, 132.14, "terminal", events=[["prime", "c02"], ["prime", "c01"]])
B("b03b", 132.14, 150.32, "terminal", events=[["prime", "c02"], ["prime", "c01"], ["run", "c03", 0.5]])
B("b03c", 150.32, 189.62, "terminal", events=[["prime", "c03"], ["run", "c01", 0.4]])
B("b04", 189.62, 235.46, "motion", spec="specs/s04.json")
B("b05", 235.46, 302.72, "motion", spec="specs/s05.json")
B("b06", 302.72, 358.62, "terminal", events=[["prime", "c04"], ["run", "c05", 0.5]])
B("b07", 358.62, 426.12, "terminal", events=[["prime", "c05"], ["run", "c06", 0.5]])
B("b08", 426.12, 508.6, "terminal", events=[["prime", "c06"], ["run", "c07", 0.5]])
B("b09a", 508.6, 543.26, "terminal", events=[["prime", "c07"], ["run", "c08", 0.4]])
B("b09b", 543.26, 578.46, "terminal", events=[["prime", "c07"], ["prime", "c08"], ["run", "c09", 0.4]])
B("b10", 578.46, 599.88, "terminal", events=[["prime", "c07"], ["prime", "c09"], ["banner", 14.9, "PAUSE AND PREDICT"]])
B("b11a", 599.88, 626.58, "terminal", events=[["prime", "c07"], ["prime", "c09"], ["run", "c10", 0.4]])
B("b11b", 626.58, 643.98, "terminal", events=[["prime", "c07"], ["prime", "c10"], ["run", "c11", 0.4]])
B("b11c", 643.98, 668.7, "terminal", events=[["prime", "c07"], ["prime", "c11"], ["run", "c12", 0.4]])
B("b12", 668.7, 737.16, "terminal", events=[["prime", "c07"], ["prime", "c12"], ["run", "c13", 0.4]])
B("b13", 737.16, 777.82, "motion", spec="specs/s13.json")
B("b14", 777.82, 835.26, "recap", segments=[["b01a", 6.0], ["b03c", 8.0], ["b04", 12.0], ["b06", 8.0], ["b07", 10.0], ["b08", 12.0], ["b09a", 6.0], ["b09b", 8.0], ["b11a", 6.0], ["b12", 8.0]])
B("b15", 835.26, 847.537, "outro")

for a, b in zip(beats, beats[1:]):
    assert abs(a["end"] - b["start"]) < 1e-6, (a["id"], b["id"])
assert abs(beats[0]["start"]) < 1e-9
assert abs(beats[-1]["end"] - 847.537) < 1e-6
json.dump({"beats": beats}, open("/workspace/ai-agents-2027/lesson09/beats_plan.json", "w"), indent=1)
print(len(beats))
