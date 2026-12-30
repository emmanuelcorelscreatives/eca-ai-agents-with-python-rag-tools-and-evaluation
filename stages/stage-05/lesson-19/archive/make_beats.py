import json
beats = []
def B(id, start, end, kind, **kw):
    beats.append({"id": id, "start": start, "end": end, "kind": kind, **kw})

B("b01a", 0.0, 25.28, "terminal", events=[["prime", "c02"], ["prime", "c01"]])
B("b01b", 25.28, 39.30, "terminal", events=[["prime", "c02"], ["prime", "c01"], ["run", "c03", 0.6]])
B("b02", 39.30, 102.30, "motion", spec="specs/s02.json")
B("b03a", 102.30, 113.10, "terminal", events=[["prime", "c03"], ["prime", "c01"]])
B("b03b", 113.10, 154.20, "terminal", events=[["prime", "c01"], ["run", "c02", 0.5]])
B("b03c", 154.20, 171.44, "terminal", events=[["prime", "c02"], ["run", "c01", 0.4]])
B("b04", 171.44, 209.60, "motion", spec="specs/s04.json")
B("b05", 209.60, 276.78, "motion", spec="specs/s05.json")
B("b06", 276.78, 373.48, "terminal", events=[["prime", "c03"], ["run", "c04", 0.5]])
B("b07", 373.48, 451.74, "terminal", events=[["prime", "c04"], ["run", "c05", 0.5], ["run", "c09", 40.0]])
B("b08", 451.74, 519.94, "terminal", events=[["prime", "c09"], ["run", "c06", 0.5]])
B("b09a", 519.94, 573.56, "terminal", events=[["prime", "c06"], ["run", "c07", 0.4], ["run", "c08", 16.0]])
B("b09", 573.56, 587.48, "terminal", events=[["prime", "c08"], ["banner", 6.0, "PAUSE AND PREDICT"]])
B("b10", 587.48, 656.16, "terminal", events=[["prime", "c08"], ["run", "c10", 0.4]])
B("b11", 656.16, 713.46, "motion", spec="specs/s12.json")
B("b12", 713.46, 754.11, "recap", segments=[["b01a", 5.0], ["b03c", 5.0], ["b04", 6.0], ["b06", 6.0], ["b07", 6.0], ["b08", 6.0], ["b09a", 6.0]])
B("b13", 754.11, 763.065, "outro")
for a, b in zip(beats, beats[1:]):
    assert abs(a["end"] - b["start"]) < 1e-6, (a["id"], b["id"])
json.dump({"beats": beats}, open("beats_plan.json", "w"), indent=1)
for i, b in enumerate(beats):
    print(i, b["id"], b["kind"], b["start"], b["end"])
