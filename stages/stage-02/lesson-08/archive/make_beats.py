import json
beats = []
def B(id, start, end, kind, **kw):
    beats.append({"id": id, "start": start, "end": end, "kind": kind, **kw})

# Scene boundaries and split points are exact Whisper word starts.
B("b01a", 0.0, 25.04, "terminal", events=[["prime", "c03"], ["prime", "c01"]])
B("b01b", 25.04, 49.26, "terminal", events=[["prime", "c03"], ["prime", "c01"], ["run", "c02", 0.4]])
B("b02", 49.26, 112.580, "motion", spec="specs/s02.json")
B("b03a", 112.580, 123.02, "terminal", events=[["prime", "c01"], ["prime", "c02"]])
B("b03b", 123.02, 153.84, "terminal", events=[["prime", "c01"], ["prime", "c02"], ["run", "c03", 0.5]])
B("b03c", 153.84, 174.36, "terminal", events=[["prime", "c03"], ["run", "c01", 0.4]])
B("b03d", 174.36, 197.411, "terminal", events=[["prime", "c03"], ["prime", "c01"], ["run", "c02", 0.4]])
B("b04", 197.411, 248.900, "motion", spec="specs/s04.json")
B("b05", 248.900, 314.504, "motion", spec="specs/s05.json")
B("b06", 314.504, 387.77, "terminal", events=[["prime", "c03"], ["run", "c04", 0.5]])
B("b07", 387.77, 455.603, "terminal", events=[["prime", "c04"], ["run", "c05", 0.5]])
B("b08", 455.603, 510.322, "terminal", events=[["prime", "c05"], ["run", "c06", 0.5]])
B("b09", 510.322, 556.081, "terminal", events=[["prime", "c01"], ["run", "c07", 0.4]])
B("b10a", 556.081, 599.48, "terminal", events=[["prime", "c07"], ["run", "c08", 0.4]])
B("b10b", 599.48, 633.187, "terminal", events=[["prime", "c08"], ["run", "c09", 0.4]])
B("b11", 633.187, 663.247, "terminal", events=[["prime", "c09"], ["banner", 23.1, "PAUSE AND PREDICT"]])
B("b12a", 663.247, 714.94, "terminal", events=[["prime", "c09"], ["run", "c10", 0.4]])
B("b12b", 714.94, 742.913, "terminal", events=[["prime", "c10"], ["run", "c11", 0.4]])
B("b13a", 742.913, 779.78, "terminal", events=[["prime", "c11"], ["run", "c12", 0.4]])
B("b13b", 779.78, 812.500, "terminal", events=[["prime", "c12"], ["run", "c13", 0.4]])
B("b14", 812.500, 856.165, "motion", spec="specs/s14.json")
B("b15", 856.165, 904.484, "recap", segments=[["b01a", 8.0], ["b01b", 4.0], ["b03c", 6.0], ["b04", 16.0], ["b06", 10.0], ["b09", 6.0], ["b10a", 8.0], ["b12a", 8.0], ["b13b", 10.0]])
B("b16", 904.484, 914.717, "outro")

for a, b in zip(beats, beats[1:]):
    assert abs(a["end"] - b["start"]) < 1e-6, (a["id"], b["id"])
assert abs(beats[0]["start"]) < 1e-9
assert abs(beats[-1]["end"] - 914.717) < 1e-6
json.dump({"beats": beats}, open("/workspace/ai-agents-2027/lesson08/beats_plan.json", "w"), indent=1)
print(len(beats))
