import json
beats = []
def B(id, start, end, kind, **kw):
    beats.append({"id": id, "start": start, "end": end, "kind": kind, **kw})

B("b01a", 0.0, 11.98, "terminal", events=[["prime", "c02"], ["prime", "c01"]])
B("b01b", 11.98, 20.72, "terminal", events=[["prime", "c02"], ["prime", "c01"]])
B("b02", 20.72, 71.60, "motion", spec="specs/s02.json")
B("b03", 71.60, 107.46, "terminal", events=[["prime", "c02"], ["run", "c01", 1.9]])
B("b04", 107.46, 153.56, "motion", spec="specs/s04.json")
B("b05", 153.56, 198.72, "motion", spec="specs/s05.json")
B("b06", 198.72, 252.74, "terminal", events=[["prime", "c02"]])
B("b07a", 252.74, 290.56, "terminal", events=[["prime", "c03"]])
B("b07b", 290.56, 323.70, "terminal", events=[["prime", "c03"]])
B("b08a", 323.70, 361.68, "terminal", events=[["prime", "c04"]])
B("b08b", 361.68, 388.96, "terminal", events=[["prime", "c15"]])
B("b09a", 388.96, 406.50, "terminal", events=[["prime", "c02"], ["run", "c06", 0.5]])
B("b09b", 406.50, 435.00, "terminal", events=[["prime", "c02"], ["prime", "c06"], ["run", "c07", 0.4]])
B("b10a", 435.00, 455.18, "terminal", events=[["prime", "c02"], ["run", "c08", 0.5]])
B("b10b", 455.18, 476.26, "terminal", events=[["prime", "c02"], ["prime", "c08"], ["run", "c09", 0.4]])
B("b11", 476.26, 496.42, "terminal", events=[["prime", "c02"], ["prime", "c09"], ["banner", 1.2, "PAUSE AND PREDICT"]])
B("b12a", 496.42, 515.22, "terminal", events=[["prime", "c02"], ["run", "c10", 0.5]])
B("b12b", 515.22, 529.86, "terminal", events=[["prime", "c02"], ["prime", "c10"], ["run", "c11", 0.4]])
B("b12c", 529.86, 542.76, "terminal", events=[["prime", "c02"], ["run", "c12", 0.5]])
B("b12d", 542.76, 551.14, "terminal", events=[["prime", "c02"], ["prime", "c12"], ["run", "c13", 0.4]])
B("b12e", 551.14, 553.72, "terminal", events=[["prime", "c14"]])
B("b13", 553.72, 596.58, "motion", spec="specs/s13.json")
B("b14", 596.58, 643.02, "recap", segments=[["b01a", 4], ["b03", 4], ["b04", 6], ["b07a", 6], ["b09b", 5], ["b10b", 5], ["b12d", 1]])
B("b15", 643.02, 654.231, "outro")
for a, b in zip(beats, beats[1:]):
    assert abs(a["end"] - b["start"]) < 1e-6, (a["id"], b["id"])
json.dump({"beats": beats}, open("beats_plan.json", "w"), indent=1)
for i, b in enumerate(beats):
    print(i, b["id"], b["kind"], b["start"], b["end"], round(b["end"]-b["start"], 2))
