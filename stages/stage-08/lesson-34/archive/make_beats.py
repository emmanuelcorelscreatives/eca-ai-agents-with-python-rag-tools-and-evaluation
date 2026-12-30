import json
beats = []
def B(id, start, end, kind, **kw):
    beats.append({"id": id, "start": start, "end": end, "kind": kind, **kw})

B("b01a", 0.0, 14.00, "terminal", events=[["prime", "c02"]])
B("b01b", 14.00, 21.10, "terminal", events=[["prime", "c02"]])
B("b02", 21.10, 77.726, "motion", spec="specs/s02.json")
B("b03a", 77.726, 92.40, "terminal", events=[["prime", "c02"]])
B("b03b", 92.40, 108.125, "terminal", events=[["prime", "c02"]])
B("b04", 108.125, 146.204, "motion", spec="specs/s04.json")
B("b05", 146.204, 191.624, "motion", spec="specs/s05.json")
B("b06a", 191.624, 223.82, "terminal", events=[["prime", "c04"]])
B("b06b", 223.82, 254.023, "terminal", events=[["prime", "c04"]])
B("b07a", 254.023, 285.70, "terminal", events=[["prime", "c05"]])
B("b07b", 285.70, 313.523, "terminal", events=[["prime", "c05"]])
B("b08a", 313.523, 351.04, "terminal", events=[["prime", "c06"]])
B("b08b", 351.04, 372.709, "terminal", events=[["prime", "c07"]])
B("b09", 372.709, 387.095, "terminal", events=[["prime", "c07"], ["banner", 1.2, "PAUSE AND PREDICT"]])
B("b10a", 387.095, 410.00, "terminal", events=[["prime", "c08"]])
B("b10b", 410.00, 433.481, "terminal", events=[["prime", "c08"]])
B("b11a", 433.481, 495.26, "terminal", events=[["prime", "c09"]])
B("b11b", 495.26, 505.76, "terminal", events=[["prime", "c10"]])
B("b11c", 505.76, 509.307, "terminal", events=[["prime", "c11"]])
B("b12", 509.307, 548.327, "motion", spec="specs/s12.json")
B("b13", 548.327, 602.706, "recap", segments=[["b01a", 2], ["b03a", 2], ["b04", 6], ["b08a", 2], ["b08b", 2], ["b10a", 2], ["b11b", 2]])
B("b14", 602.706, 616.465, "outro")
for a, b in zip(beats, beats[1:]):
    assert abs(a["end"] - b["start"]) < 1e-6, (a["id"], b["id"])
json.dump({"beats": beats}, open("beats_plan.json", "w"), indent=1)
for i, b in enumerate(beats):
    print(i, b["id"], b["kind"], b["start"], b["end"], round(b["end"]-b["start"], 2))
