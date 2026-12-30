import json
beats = []
def B(id, start, end, kind, **kw):
    beats.append({"id": id, "start": start, "end": end, "kind": kind, **kw})

B("b01a", 0.0, 13.60, "terminal", events=[["prime", "c16"], ["prime", "c01"]])
B("b01b", 13.60, 31.99, "terminal", events=[["prime", "c05"]])
B("b02", 31.99, 95.67, "motion", spec="specs/s02.json")
B("b03a", 95.67, 133.16, "terminal", events=[["prime", "c16"], ["prime", "c01"]])
B("b03b", 133.16, 154.23, "terminal", events=[["prime", "c16"], ["run", "c02", 0.5]])
B("b04", 154.23, 205.42, "motion", spec="specs/s04.json")
B("b05", 205.42, 274.85, "motion", spec="specs/s05.json")
B("b06a", 274.85, 313.90, "terminal", events=[["prime", "c03"]])
B("b06b", 313.90, 358.67, "terminal", events=[["prime", "c04"]])
B("b07", 358.67, 407.30, "terminal", events=[["prime", "c05"]])
B("b08a", 407.30, 458.08, "terminal", events=[["prime", "c06"]])
B("b08b", 458.08, 491.46, "terminal", events=[["prime", "c07"]])
B("b09", 491.46, 537.53, "terminal", events=[["prime", "c17"], ["prime", "c08"]])
B("b10a", 537.53, 553.96, "terminal", events=[["prime", "c16"], ["run", "c09", 0.5]])
B("b10b", 553.96, 573.68, "terminal", events=[["prime", "c09"], ["run", "c10", 0.4]])
B("b11", 573.68, 594.78, "terminal", events=[["prime", "c16"], ["prime", "c10"], ["banner", 1.2, "PAUSE AND PREDICT"]])
B("b12a", 594.78, 618.48, "terminal", events=[["prime", "c16"], ["run", "c11", 0.5]])
B("b12b", 618.48, 634.18, "terminal", events=[["prime", "c16"], ["prime", "c11"], ["run", "c12", 0.4]])
B("b12c", 634.18, 643.68, "terminal", events=[["prime", "c16"], ["prime", "c12"], ["run", "c13", 0.4]])
B("b12d", 643.68, 661.92, "terminal", events=[["prime", "c16"], ["run", "c14", 0.4]])
B("b12e", 661.92, 665.80, "terminal", events=[["prime", "c14"], ["run", "c15", 0.3]])
B("b13", 665.80, 713.78, "motion", spec="specs/s13.json")
B("b14", 713.78, 762.41, "recap", segments=[["b01a", 5], ["b03a", 5], ["b04", 6], ["b06b", 6], ["b08a", 6], ["b09", 6], ["b12a", 6]])
B("b15", 762.41, 771.364, "outro")
for a, b in zip(beats, beats[1:]):
    assert abs(a["end"] - b["start"]) < 1e-6, (a["id"], b["id"])
json.dump({"beats": beats}, open("beats_plan.json", "w"), indent=1)
for i, b in enumerate(beats):
    print(i, b["id"], b["kind"], b["start"], b["end"], round(b["end"]-b["start"], 2))
