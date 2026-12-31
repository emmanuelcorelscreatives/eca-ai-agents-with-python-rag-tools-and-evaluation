import json
beats = []
def B(id, start, end, kind, **kw):
    beats.append({"id": id, "start": start, "end": end, "kind": kind, **kw})

B("b01a", 0.0, 16.600, "terminal", events=[["prime", "c02"]])
B("b01b", 16.600, 29.120, "terminal", events=[["prime", "c02"]])
B("b02", 29.120, 77.440, "motion", spec="specs/s02.json")
B("b03a", 77.440, 96.440, "terminal", events=[["prime", "c12"], ["run", "c01", 8.0]])
B("b03b", 96.440, 111.200, "terminal", events=[["prime", "c01"]])
B("b03c", 111.200, 129.240, "terminal", events=[["prime", "c01"], ["run", "c02", 2.4]])
B("b04", 129.240, 170.200, "motion", spec="specs/s04.json")
B("b05", 170.200, 214.690, "motion", spec="specs/s05.json")
B("b06a", 214.690, 236.800, "terminal", events=[["prime", "c03"]])
B("b06b", 236.800, 256.940, "terminal", events=[["prime", "c03"]])
B("b06c", 256.940, 276.750, "terminal", events=[["prime", "c03"]])
B("b07a", 276.750, 294.980, "terminal", events=[["prime", "c04"]])
B("b07b", 294.980, 307.060, "terminal", events=[["prime", "c04"]])
B("b07c", 307.060, 322.170, "terminal", events=[["prime", "c04"]])
B("b08a", 322.170, 342.900, "terminal", events=[["prime", "c02"], ["run", "c05", 2.6]])
B("b08b", 342.900, 365.900, "terminal", events=[["prime", "c05"], ["run", "c06", 12.0]])
B("b09a", 365.900, 382.540, "terminal", events=[["prime", "c07"]])
B("b09b", 382.540, 404.060, "terminal", events=[["prime", "c07"]])
B("b09c", 404.060, 424.300, "terminal", events=[["prime", "c07"], ["run", "c08", 8.0]])
B("b09d", 424.300, 442.470, "terminal", events=[["prime", "c08"], ["run", "c09", 6.5]])
B("b10", 442.470, 457.820, "terminal", events=[["prime", "c09"], ["banner", 1.2, "PAUSE AND PREDICT"]])
B("b11a", 457.820, 473.740, "terminal", events=[["prime", "c09"], ["run", "c10", 2.2]])
B("b11b", 473.740, 493.860, "terminal", events=[["prime", "c10"]])
B("b11c", 493.860, 506.150, "terminal", events=[["prime", "c11"]])
B("b12", 506.150, 559.250, "motion", spec="specs/s12.json")
B("b13", 559.250, 596.040, "recap", segments=[["b01a", 2], ["b03c", 3], ["b04", 6], ["b08b", 4], ["b09d", 3], ["b11a", 2]])
B("b14", 596.040, 607.558, "outro")
for a, b in zip(beats, beats[1:]):
    assert abs(a["end"] - b["start"]) < 1e-6, (a["id"], b["id"])
json.dump({"beats": beats}, open("beats_plan.json", "w"), indent=1)
for i, b in enumerate(beats):
    d = round(b["end"]-b["start"], 2)
    flag = " LONG" if b["kind"]=="terminal" and d>24 else ""
    print(i, b["id"], b["kind"], b["start"], b["end"], d, flag)
