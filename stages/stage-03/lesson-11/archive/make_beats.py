import json
beats = []
def B(id, start, end, kind, **kw):
    beats.append({"id": id, "start": start, "end": end, "kind": kind, **kw})

B("b01a", 0.0, 20.66, "terminal", events=[["prime", "c03"], ["prime", "c01"]])
B("b01b", 20.66, 40.6, "terminal", events=[["prime", "c03"], ["prime", "c01"], ["run", "c02", 0.6]])
B("b02", 40.6, 99.1, "motion", spec="specs/s02.json")
B("b03a", 99.1, 108.38, "terminal", events=[["prime", "c02"], ["prime", "c01"]])
B("b03b", 108.38, 130.64, "terminal", events=[["prime", "c02"], ["prime", "c01"], ["run", "c03", 0.5]])
B("b03c", 130.64, 159.88, "terminal", events=[["prime", "c03"], ["run", "c01", 0.4]])
B("b04", 159.88, 202.24, "motion", spec="specs/s04.json")
B("b05", 202.24, 244.14, "motion", spec="specs/s05.json")
B("b06", 244.14, 309.1, "terminal", events=[["prime", "c04"], ["run", "c05", 0.5]])
B("b07", 309.1, 373.98, "terminal", events=[["prime", "c05"], ["run", "c06", 0.5]])
B("b08", 373.98, 414.96, "terminal", events=[["prime", "c06"], ["run", "c07", 0.4]])
B("b09", 414.96, 435.74, "terminal", events=[["prime", "c06"], ["prime", "c07"], ["banner", 12.0, "PAUSE AND PREDICT"]])
B("b10a", 435.74, 460.7, "terminal", events=[["prime", "c06"], ["prime", "c07"], ["run", "c08", 0.4]])
B("b10b", 460.7, 486.0, "terminal", events=[["prime", "c07"], ["prime", "c08"], ["run", "c09", 0.4]])
B("b11", 486.0, 548.94, "terminal", events=[["prime", "c05"], ["prime", "c09"], ["run", "c10", 0.4]])
B("b12", 548.94, 591.44, "motion", spec="specs/s12.json")
B("b13", 591.44, 628.28, "recap", segments=[["b01a", 5.0], ["b03c", 6.0], ["b04", 8.0], ["b06", 6.0], ["b07", 6.0], ["b08", 5.0], ["b10a", 5.0], ["b10b", 4.0], ["b11", 6.0]])
B("b14", 628.28, 641.465, "outro")

for a, b in zip(beats, beats[1:]):
    assert abs(a["end"] - b["start"]) < 1e-6, (a["id"], b["id"])
json.dump({"beats": beats}, open("beats_plan.json", "w"), indent=1)
print(len(beats))
