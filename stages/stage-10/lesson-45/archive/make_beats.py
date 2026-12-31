import json
beats = []
def B(id, start, end, kind, **kw):
    beats.append({"id": id, "start": start, "end": end, "kind": kind, **kw})

B("b01a", 0.000, 16.420, "terminal", events=[["prime", "c01"]])
B("b01b", 16.420, 27.220, "terminal", events=[["prime", "c01"]])
B("b02",  27.220, 79.920, "motion", spec="specs/s02.json")
B("b03a", 79.920, 96.760, "terminal", events=[["prime", "c05"], ["run", "c01", 1.4]])
B("b03b", 96.760, 117.280, "terminal", events=[["prime", "c01"]])
B("b04",  117.280, 161.080, "motion", spec="specs/s04.json")
B("b05",  161.080, 207.240, "motion", spec="specs/s05.json")
B("b06a", 207.240, 230.760, "terminal", events=[["prime", "c11"]])
B("b06b", 230.760, 249.640, "terminal", events=[["prime", "c03"]])
B("b06c", 249.640, 263.280, "terminal", events=[["prime", "c03"]])
B("b07a", 263.280, 285.960, "terminal", events=[["prime", "c04"]])
B("b07b", 285.960, 302.550, "terminal", events=[["prime", "c04"]])
B("b07c", 302.550, 318.560, "terminal", events=[["prime", "c04"]])
B("b08a", 318.560, 336.200, "terminal", events=[["prime", "c05"]])
B("b08b", 336.200, 355.100, "terminal", events=[["prime", "c05"]])
B("b08c", 355.100, 369.420, "terminal", events=[["prime", "c05"]])
B("b09a", 369.420, 390.600, "terminal", events=[["prime", "c01"], ["run", "c02", 2.0]])
B("b09b", 390.600, 406.340, "terminal", events=[["prime", "c02"]])
B("b09c", 406.340, 418.020, "terminal", events=[["prime", "c02"]])
B("b10a", 418.020, 436.640, "terminal", events=[["prime", "c02"], ["run", "c06", 2.0]])
B("b10b", 436.640, 450.040, "terminal", events=[["prime", "c06"]])
B("b10c", 450.040, 464.620, "terminal", events=[["prime", "c06"], ["run", "c07", 1.2]])
B("b10d", 464.620, 474.840, "terminal", events=[["prime", "c07"]])
B("b10e", 474.840, 489.960, "terminal", events=[["prime", "c07"], ["run", "c08", 1.8]])
B("b11",  489.960, 509.560, "terminal", events=[["prime", "c08"], ["banner", 1.2, "PAUSE AND PREDICT"]])
B("b12a", 509.560, 529.160, "terminal", events=[["prime", "c08"], ["run", "c09", 1.6]])
B("b12b", 529.160, 540.520, "terminal", events=[["prime", "c09"]])
B("b12c", 540.520, 556.000, "terminal", events=[["prime", "c10"]])
B("b13",  556.000, 600.480, "motion", spec="specs/s13.json")
B("b14",  600.480, 638.220, "recap", segments=[["b01a", 2], ["b03a", 4], ["b04", 6], ["b09a", 4], ["b10c", 4], ["b12a", 3]])
B("b15",  638.220, 648.772, "outro")

for a, b in zip(beats, beats[1:]):
    assert abs(a["end"] - b["start"]) < 1e-6, (a["id"], b["id"])
json.dump({"beats": beats}, open("beats_plan.json", "w"), indent=1)
for i, b in enumerate(beats):
    d = round(b["end"] - b["start"], 2)
    flag = " LONG" if b["kind"] == "terminal" and d > 24 else ""
    print(i, b["id"], b["kind"], d, flag)
