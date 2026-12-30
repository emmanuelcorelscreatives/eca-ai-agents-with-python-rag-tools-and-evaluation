import json
beats = []
def B(id, start, end, kind, **kw):
    beats.append({"id": id, "start": start, "end": end, "kind": kind, **kw})

B("b01a", 0.0, 14.00, "terminal", events=[["prime", "c01"]])
B("b01b", 14.00, 26.22, "terminal", events=[["prime", "c01"]])
B("b02", 26.22, 100.14, "motion", spec="specs/s02.json")
B("b03a", 100.14, 124.00, "terminal", events=[["prime", "c01"]])
B("b03b", 124.00, 146.21, "terminal", events=[["prime", "c01"]])
B("b04", 146.21, 194.84, "motion", spec="specs/s04.json")
B("b05", 194.84, 258.84, "motion", spec="specs/s05.json")
B("b06a", 258.84, 300.14, "terminal", events=[["prime", "c03"]])
B("b06b", 300.14, 319.62, "terminal", events=[["prime", "c04"]])
B("b07a", 319.62, 364.00, "terminal", events=[["prime", "c05"]])
B("b07b", 364.00, 407.93, "terminal", events=[["prime", "c05"]])
B("b08a", 407.93, 446.00, "terminal", events=[["prime", "c06"]])
B("b08b", 446.00, 483.44, "terminal", events=[["prime", "c06"]])
B("b09", 483.44, 524.08, "terminal", events=[["prime", "c07"]])
B("b10", 524.08, 545.18, "terminal", events=[["prime", "c07"], ["banner", 1.2, "PAUSE AND PREDICT"]])
B("b11a", 545.18, 581.90, "terminal", events=[["prime", "c08"]])
B("b11b", 581.90, 606.34, "terminal", events=[["prime", "c09"]])
B("b11c", 606.34, 626.82, "terminal", events=[["prime", "c10"]])
B("b11d", 626.82, 640.82, "terminal", events=[["prime", "c11"]])
B("b11e", 640.82, 643.42, "terminal", events=[["prime", "c12"]])
B("b12", 643.42, 698.45, "motion", spec="specs/s13.json")
B("b13", 698.45, 760.51, "recap", segments=[["b01a", 2], ["b03a", 2], ["b04", 6], ["b06a", 4], ["b09", 2], ["b11a", 2], ["b11b", 2]])
B("b14", 760.51, 770.745, "outro")
for a, b in zip(beats, beats[1:]):
    assert abs(a["end"] - b["start"]) < 1e-6, (a["id"], b["id"])
json.dump({"beats": beats}, open("beats_plan.json", "w"), indent=1)
for i, b in enumerate(beats):
    print(i, b["id"], b["kind"], b["start"], b["end"], round(b["end"]-b["start"], 2))
