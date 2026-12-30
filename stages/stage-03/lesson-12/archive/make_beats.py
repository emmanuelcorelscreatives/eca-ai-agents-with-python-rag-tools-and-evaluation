import json
beats = []
def B(id, start, end, kind, **kw):
    beats.append({"id": id, "start": start, "end": end, "kind": kind, **kw})

B("b01a", 0.0, 22.94, "terminal", events=[["prime", "c03"], ["prime", "c01"]])
B("b01b", 22.94, 44.36, "terminal", events=[["prime", "c03"], ["prime", "c01"], ["run", "c02", 0.6]])
B("b02", 44.36, 116.38, "motion", spec="specs/s02.json")
B("b03a", 116.38, 127.64, "terminal", events=[["prime", "c02"], ["prime", "c01"]])
B("b03b", 127.64, 152.22, "terminal", events=[["prime", "c02"], ["prime", "c01"], ["run", "c03", 0.5]])
B("b03c", 152.22, 182.96, "terminal", events=[["prime", "c03"], ["run", "c01", 0.4]])
B("b04", 182.96, 223.22, "motion", spec="specs/s04.json")
B("b05", 223.22, 273.36, "motion", spec="specs/s05.json")
B("b06", 273.36, 373.28, "terminal", events=[["prime", "c04"], ["run", "c05", 0.5]])
B("b07", 373.28, 455.28, "terminal", events=[["prime", "c04"], ["run", "c06", 0.5]])
B("b08", 455.28, 538.36, "terminal", events=[["prime", "c06"], ["run", "c07", 0.5]])
B("b09a", 538.36, 580.26, "terminal", events=[["prime", "c07"], ["run", "c08", 0.4], ["run", "c09", 8.0]])
B("b09", 580.26, 597.58, "terminal", events=[["prime", "c07"], ["prime", "c09"], ["banner", 10.0, "PAUSE AND PREDICT"]])
B("b10", 597.58, 674.40, "terminal", events=[["prime", "c09"], ["run", "c10", 0.4], ["run", "c12", 28.0], ["run", "c13", 48.0]])
B("b11", 674.40, 748.85, "terminal", events=[["prime", "c12"], ["prime", "c13"], ["run", "c11", 0.4]])
B("b12", 748.85, 791.38, "motion", spec="specs/s12.json")
B("b13", 791.38, 836.90, "recap", segments=[["b01a", 5.0], ["b03c", 6.0], ["b04", 8.0], ["b06", 7.0], ["b07", 7.0], ["b08", 7.0], ["b09a", 5.0], ["b10", 6.0], ["b11", 5.0]])
B("b14", 836.90, 845.604, "outro")
for a, b in zip(beats, beats[1:]):
    assert abs(a["end"] - b["start"]) < 1e-6, (a["id"], b["id"])
json.dump({"beats": beats}, open("beats_plan.json", "w"), indent=1)
print(len(beats))
