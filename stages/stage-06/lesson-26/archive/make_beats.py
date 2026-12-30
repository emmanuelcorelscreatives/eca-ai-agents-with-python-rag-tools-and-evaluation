import json
beats = []
def B(id, start, end, kind, **kw):
    beats.append({"id": id, "start": start, "end": end, "kind": kind, **kw})

B("b01a", 0.0, 17.80, "terminal", events=[["prime", "c01"]])
B("b01b", 17.80, 30.06, "terminal", events=[["prime", "c01"]])
B("b02", 30.06, 99.48, "motion", spec="specs/s02.json")
B("b03a", 99.48, 135.24, "terminal", events=[["prime", "c01"]])
B("b03b", 135.24, 173.64, "terminal", events=[["prime", "c01"]])
B("b04", 173.64, 237.34, "motion", spec="specs/s04.json")
B("b05", 237.34, 302.42, "motion", spec="specs/s05.json")
B("b06a", 302.42, 343.96, "terminal", events=[["prime", "c02"]])
B("b06b", 343.96, 376.64, "terminal", events=[["prime", "c12"]])
B("b07a", 376.64, 426.20, "terminal", events=[["prime", "c03"]])
B("b07b", 426.20, 461.54, "terminal", events=[["prime", "c04"]])
B("b07c", 461.54, 483.48, "terminal", events=[["prime", "c05"]])
B("b08", 483.48, 548.66, "terminal", events=[["prime", "c06"]])
B("b09", 548.66, 594.12, "terminal", events=[["prime", "c07"]])
B("b10", 594.12, 618.38, "terminal", events=[["prime", "c07"], ["banner", 1.2, "PAUSE AND PREDICT"]])
B("b11a", 618.38, 656.58, "terminal", events=[["prime", "c08"]])
B("b11b", 656.58, 690.42, "terminal", events=[["prime", "c09"]])
B("b11c", 690.42, 702.76, "terminal", events=[["prime", "c10"]])
B("b11d", 702.76, 706.10, "terminal", events=[["prime", "c11"]])
B("b12", 706.10, 763.96, "motion", spec="specs/s13.json")
B("b13", 763.96, 831.82, "recap", segments=[["b01a", 2], ["b03a", 2], ["b04", 6], ["b07a", 4], ["b08", 2], ["b09", 2], ["b11a", 2]])
B("b14", 831.82, 844.645, "outro")
for a, b in zip(beats, beats[1:]):
    assert abs(a["end"] - b["start"]) < 1e-6, (a["id"], b["id"])
json.dump({"beats": beats}, open("beats_plan.json", "w"), indent=1)
for i, b in enumerate(beats):
    print(i, b["id"], b["kind"], b["start"], b["end"], round(b["end"]-b["start"], 2))
