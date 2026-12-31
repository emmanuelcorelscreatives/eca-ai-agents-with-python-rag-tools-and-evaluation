import json
beats = []
def B(id, start, end, kind, **kw):
    beats.append({"id": id, "start": start, "end": end, "kind": kind, **kw})

B("b01a", 0.0, 13.220, "terminal", events=[["prime", "c01"]])
B("b01b", 13.220, 24.240, "terminal", events=[["prime", "c01"]])
B("b02", 24.240, 71.920, "motion", spec="specs/s02.json")
B("b03a", 71.920, 90.220, "terminal", events=[["prime", "c12"], ["run", "c01", 8.2]])
B("b03b", 90.220, 103.800, "terminal", events=[["prime", "c01"]])
B("b03c", 103.800, 124.940, "terminal", events=[["prime", "c01"], ["run", "c02", 2.6]])
B("b04", 124.940, 163.180, "motion", spec="specs/s04.json")
B("b05", 163.180, 205.900, "motion", spec="specs/s05.json")
B("b06a", 205.900, 225.600, "terminal", events=[["prime", "c03"]])
B("b06b", 225.600, 248.320, "terminal", events=[["prime", "c03"]])
B("b07a", 248.320, 272.260, "terminal", events=[["prime", "c04"]])
B("b07b", 272.260, 291.100, "terminal", events=[["prime", "c04"]])
B("b07c", 291.100, 312.240, "terminal", events=[["prime", "c04"]])
B("b08a", 312.240, 335.300, "terminal", events=[["prime", "c02"], ["run", "c05", 2.4]])
B("b08b", 335.300, 348.040, "terminal", events=[["prime", "c05"], ["run", "c06", 2.8]])
B("b08c", 348.040, 361.080, "terminal", events=[["prime", "c06"]])
B("b09a", 361.080, 380.540, "terminal", events=[["prime", "c06"], ["run", "c07", 2.2]])
B("b09b", 380.540, 398.820, "terminal", events=[["prime", "c07"]])
B("b09c", 398.820, 411.140, "terminal", events=[["prime", "c08"]])
B("b09d", 411.140, 423.180, "terminal", events=[["prime", "c08"]])
B("b10", 423.180, 439.460, "terminal", events=[["prime", "c07"], ["banner", 1.2, "PAUSE AND PREDICT"]])
B("b11a", 439.460, 457.560, "terminal", events=[["prime", "c07"], ["run", "c09", 2.0]])
B("b11b", 457.560, 471.720, "terminal", events=[["prime", "c09"]])
B("b11c", 471.720, 484.240, "terminal", events=[["prime", "c10"]])
B("b12", 484.240, 529.180, "motion", spec="specs/s12.json")
B("b13", 529.180, 563.480, "recap", segments=[["b01a", 2], ["b03c", 3], ["b04", 6], ["b08b", 4], ["b09a", 3], ["b11a", 2]])
B("b14", 563.480, 573.598, "outro")
for a, b in zip(beats, beats[1:]):
    assert abs(a["end"] - b["start"]) < 1e-6, (a["id"], b["id"])
json.dump({"beats": beats}, open("beats_plan.json", "w"), indent=1)
for i, b in enumerate(beats):
    d = round(b["end"]-b["start"], 2)
    flag = " LONG" if b["kind"]=="terminal" and d>24 else ""
    print(i, b["id"], b["kind"], b["start"], b["end"], d, flag)
