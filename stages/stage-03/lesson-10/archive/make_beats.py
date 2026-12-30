import json
beats = []
def B(id, start, end, kind, **kw):
    beats.append({"id": id, "start": start, "end": end, "kind": kind, **kw})

# Scene boundaries and split points are exact Whisper word starts.
B("b01a", 0.0, 27.26, "terminal", events=[["prime", "c03"], ["prime", "c01"]])
B("b01b", 27.26, 50.28, "terminal", events=[["prime", "c03"], ["prime", "c01"], ["run", "c02", 0.6]])
B("b02", 50.28, 107.4, "motion", spec="specs/s02.json")
B("b03a", 107.4, 117.53, "terminal", events=[["prime", "c02"], ["prime", "c01"]])
B("b03b", 117.53, 138.36, "terminal", events=[["prime", "c02"], ["prime", "c01"], ["run", "c03", 0.5]])
B("b03c", 138.36, 168.26, "terminal", events=[["prime", "c03"], ["run", "c01", 0.4]])
B("b04", 168.26, 216.16, "motion", spec="specs/s04.json")
B("b05", 216.16, 271.7, "motion", spec="specs/s05.json")
B("b06", 271.7, 330.78, "terminal", events=[["prime", "c04"], ["run", "c06", 0.5]])
B("b07", 330.78, 388.44, "terminal", events=[["prime", "c05"], ["run", "c07", 0.5]])
B("b08", 388.44, 452.58, "terminal", events=[["prime", "c06"], ["run", "c08", 0.5]])
B("b09a", 452.58, 482.96, "terminal", events=[["prime", "c08"], ["run", "c09", 0.4]])
B("b09b", 482.96, 504.42, "terminal", events=[["prime", "c08"], ["prime", "c09"], ["run", "c10", 0.4]])
B("b10", 504.42, 524.08, "terminal", events=[["prime", "c08"], ["prime", "c10"], ["banner", 11.5, "PAUSE AND PREDICT"]])
B("b11a", 524.08, 550.02, "terminal", events=[["prime", "c08"], ["prime", "c10"], ["run", "c11", 0.4]])
B("b11b", 550.02, 576.12, "terminal", events=[["prime", "c08"], ["prime", "c11"], ["run", "c12", 0.4]])
B("b12", 576.12, 627.06, "terminal", events=[["prime", "c07"], ["prime", "c12"], ["run", "c13", 0.4]])
B("b13", 627.06, 663.06, "motion", spec="specs/s13.json")
B("b14", 663.06, 707.72, "recap", segments=[["b01a", 6.0], ["b03c", 8.0], ["b04", 12.0], ["b06", 8.0], ["b07", 8.0], ["b08", 10.0], ["b09a", 6.0], ["b11a", 6.0], ["b11b", 5.0], ["b12", 8.0]])
B("b15", 707.72, 718.545, "outro")

for a, b in zip(beats, beats[1:]):
    assert abs(a["end"] - b["start"]) < 1e-6, (a["id"], b["id"])
assert abs(beats[0]["start"]) < 1e-9
json.dump({"beats": beats}, open("/workspace/ai-agents-2027/lesson10/beats_plan.json", "w"), indent=1)
print(len(beats))
