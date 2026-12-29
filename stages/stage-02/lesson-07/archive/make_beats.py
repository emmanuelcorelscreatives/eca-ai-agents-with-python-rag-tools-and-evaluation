import json
beats = []
def B(id, start, end, kind, **kw):
    beats.append({"id": id, "start": start, "end": end, "kind": kind, **kw})

S = dict(s01=0.0, s02=32.959, s03=76.785, s04=178.60, s05=236.144, s06=279.003, s07=382.676,
         s08=445.075, s09=519.621, s10=622.641, s11=712.86, s12=730.32, s13=804.666, s14=861.292,
         s15=930.405, s16=976.791, s17=1027.017, end=1037.25)

B("b01", S["s01"], S["s02"], "terminal", events=[["prime", "c04"], ["run", "c03", 11.3]])
B("b02", S["s02"], S["s03"], "motion", spec="specs/s02.json")
B("b03a", S["s03"], 107.92, "terminal", events=[["prime", "c01"], ["run", "c22", 1.6]])
B("b03b", 107.92, 139.24, "terminal", events=[["prime", "c22"], ["run", "c23", 0.6]])
B("b03c", 139.24, 152.50, "terminal", events=[["prime", "c23"], ["run", "c03", 0.6]])
B("b03d", 152.50, 167.32, "terminal", events=[["prime", "c03"], ["run", "c04", 0.6]])
B("b03e", 167.32, 178.60, "terminal", events=[["prime", "c04"], ["run", "c05", 0.6]])
B("b04", S["s04"], S["s05"], "motion", spec="specs/s04.json")
B("b05", S["s05"], S["s06"], "motion", spec="specs/s05.json")
B("b06a", S["s06"], 306.58, "terminal", events=[["prime_prompt"], ["run", "c06", 3.6]])
B("b06b", 306.58, 347.24, "terminal", events=[["prime", "c06"], ["clear_show", "c07", 0.6]])
B("b06c", 347.24, S["s07"], "terminal", events=[["prime", "c07"], ["run", "c08", 16.2], ["run", "c09", 21.5]])
B("b07", S["s07"], S["s08"], "terminal", events=[["prime_prompt"], ["clear_show", "c10", 1.2]])
B("b08a", S["s08"], 475.44, "terminal", events=[["prime", "c10"], ["clear_show", "c11a", 0.6]])
B("b08b", 475.44, S["s09"], "terminal", events=[["prime", "c11a"], ["clear_show", "c11b", 0.6]])
B("b09a", S["s09"], 558.12, "terminal", events=[["prime", "c11b"], ["clear_show", "c12a", 0.6]])
B("b09b", 558.12, 590.40, "terminal", events=[["prime", "c12a"], ["clear_show", "c12b", 0.6]])
B("b09c", 590.40, S["s10"], "terminal", events=[["prime", "c12b"], ["clear_show", "c12c", 0.6]])
B("b10a", S["s10"], 657.02, "terminal", events=[["prime", "c12c"], ["clear_show", "c13a", 0.6]])
B("b10b", 657.02, S["s11"], "terminal", events=[["prime", "c13a"], ["clear_show", "c13b", 0.6]])
B("b11", S["s11"], S["s12"], "terminal", events=[["prime", "c13b"], ["banner", 9.6, "PAUSE AND PREDICT"]])
B("b12a", S["s12"], 743.32, "terminal", events=[["prime_prompt"], ["clear_show", "c14", 0.6]])
B("b12b", 743.32, 756.44, "terminal", events=[["prime", "c14"], ["clear_show", "c15", 0.6]])
B("b12c", 756.44, 773.06, "terminal", events=[["prime", "c15"], ["clear_show", "c16", 0.6]])
B("b12d", 773.06, 790.92, "terminal", events=[["prime", "c16"], ["clear_show", "c17", 0.7]])
B("b12e", 790.92, S["s13"], "terminal", events=[["prime", "c17"], ["clear_show", "c18", 0.6]])
B("b13", S["s13"], S["s14"], "terminal", events=[["prime", "c18"], ["clear_show", "c19", 2.8]])
B("b14", S["s14"], S["s15"], "terminal", events=[["prime", "c19"], ["clear_show", "c20", 0.6]])
B("b15", S["s15"], S["s16"], "motion", spec="specs/s15.json")
B("b16", S["s16"], S["s17"], "recap", segments=[["b01", 16.0], ["b03d", 8.0], ["b04", 30.0], ["b07", 30.0], ["b10b", 30.0], ["b12a", 8.0], ["b13", 30.0], ["b14", 20.0]])
B("b17", S["s17"], S["end"], "outro")
for a, b in zip(beats, beats[1:]):
    assert abs(a["end"] - b["start"]) < 1e-6, (a["id"], b["id"])
json.dump({"beats": beats}, open("/workspace/ai-agents-2027/lesson07/beats_plan.json", "w"), indent=1)
print(len(beats))
