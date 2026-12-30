import json
from pathlib import Path

def spec(duration, headline, accent, subtitle, nodes, connectors):
    return {
        "format": "4k",
        "fps": 30,
        "duration": duration,
        "auto_sfx": False,
        "headlines": [{"t": -1, "text": headline, "accent": accent, "accent_color": "cyan", "subtitle": subtitle}],
        "nodes": nodes,
        "connectors": connectors,
    }

def node(id, label, sub, x, y, w, h, t, icon, color):
    return {"id": id, "icon": icon, "color": color, "label": label, "sublabel": sub, "t_in": t, "x": x, "y": y, "w": w, "h": h}

specs = {
"s02.json": spec(48, "Lesson 38: DeepEval Answer Tests", "DeepEval", "Faithfulness and answer relevancy in pytest", [
    node("a", "Lesson 37", "Retrieval metrics scored documents", 380, 360, 560, 180, -1, "lucide:search", "cyan"),
    node("b", "Answer Evaluation", "Score the answer itself", 960, 360, 560, 180, -1, "lucide:scale", "orange"),
    node("c", "Faithfulness", "Claims versus retrieval context", 1540, 360, 560, 180, 18.0, "lucide:receipt", "green"),
    node("d", "Answer Relevancy", "Statements versus the question", 620, 760, 680, 180, 28.0, "lucide:message-circle-question", "cyan"),
    node("e", "Pytest Lock", "Six DeepEval answer tests", 1320, 760, 660, 180, 36.0, "lucide:lock", "orange"),
], [
    {"from": "a", "to": "b", "type": "straight", "color": "orange", "t_in": 8.0},
    {"from": "b", "to": "c", "type": "straight", "color": "green", "t_in": 18.2},
    {"from": "c", "to": "d", "type": "curve", "color": "cyan", "t_in": 28.2},
    {"from": "d", "to": "e", "type": "straight", "color": "orange", "t_in": 36.2},
]),
"s04.json": spec(49, "Two Checks at the Shop Counter", "Checks", "Stay faithful to the receipt, and answer the question", [
    node("a", "Customer Question", "What is the refund window?", 430, 360, 680, 180, -1, "lucide:message-circle-question", "cyan"),
    node("b", "Receipt", "Refunds within 30 days", 1490, 360, 680, 180, 8.0, "lucide:receipt", "orange"),
    node("c", "Faithfulness Check", "90 days contradicts 30 days", 430, 760, 700, 180, 16.0, "lucide:scale", "green"),
    node("d", "Relevancy Check", "Cafeteria answer misses the question", 1490, 760, 720, 180, 24.0, "lucide:circle-x", "orange"),
], [
    {"from": "a", "to": "b", "type": "straight", "color": "orange", "t_in": 8.2},
    {"from": "b", "to": "c", "type": "curve", "color": "green", "t_in": 16.2},
    {"from": "c", "to": "d", "type": "straight", "color": "orange", "t_in": 24.2},
]),
"s05.json": spec(46, "DeepEval Answer Test Design", "Design", "Four cases, a local judge, and a pytest lock", [
    node("a", "1. Four Answer Cases", "Grounded, invented, off topic, mixed", 360, 380, 600, 180, -1, "lucide:list-checks", "cyan"),
    node("b", "2. DeepEval Test Case", "Question, answer, context", 980, 380, 560, 180, 8.0, "lucide:file-check", "orange"),
    node("c", "3. Local Judge", "Offline and repeatable", 1560, 380, 540, 180, 16.0, "lucide:scale", "green"),
    node("d", "4. Threshold 0.75", "Faithfulness and relevancy", 620, 760, 640, 180, 26.0, "lucide:gauge", "cyan"),
    node("e", "5. Pytest Lock", "Fail if a bad answer passes", 1320, 760, 660, 180, 34.0, "lucide:lock", "orange"),
], [
    {"from": "a", "to": "b", "type": "straight", "color": "orange", "t_in": 8.2},
    {"from": "b", "to": "c", "type": "straight", "color": "green", "t_in": 16.2},
    {"from": "c", "to": "d", "type": "curve", "color": "cyan", "t_in": 26.2},
    {"from": "d", "to": "e", "type": "straight", "color": "orange", "t_in": 34.2},
]),
"s12.json": spec(55, "Production Reality Check", "Production", "Keep both scores, and read the threshold", [
    node("a", "Local Judge", "Same verdict on every run", 430, 360, 680, 180, -1, "lucide:scale", "cyan"),
    node("b", "Narrow Checks", "Numbers, words, and sentences", 1490, 360, 700, 180, 12.0, "lucide:list-checks", "orange"),
    node("c", "Threshold 0.75", "A 0.5 mixed answer fails", 430, 760, 680, 180, 28.0, "lucide:gauge", "green"),
    node("d", "Keep Both Scores", "Relevant can still be unfaithful", 1490, 760, 720, 180, 40.0, "lucide:shield-check", "cyan"),
], [
    {"from": "a", "to": "b", "type": "straight", "color": "orange", "t_in": 12.2},
    {"from": "b", "to": "c", "type": "curve", "color": "green", "t_in": 28.2},
    {"from": "c", "to": "d", "type": "straight", "color": "cyan", "t_in": 40.2},
]),
"short_motion.json": spec(22, "90 Days Was Not in the Policy", "90", "Faithfulness and answer relevancy in pytest", [
    node("a", "Invented Answer", "90 days, policy says 30", 520, 560, 700, 190, -1, "lucide:receipt", "orange"),
    node("b", "DeepEval in Pytest", "Faithfulness 0.0000", 1400, 560, 700, 190, 6, "lucide:scale", "cyan"),
], [
    {"from": "a", "to": "b", "type": "straight", "color": "cyan", "t_in": 6.2},
]),
}
out = Path("/workspace/ai-agents-2027/lesson38/specs")
out.mkdir(exist_ok=True)
for name, data in specs.items():
    (out / name).write_text(json.dumps(data, indent=2) + "\n")
    for n in data["nodes"]:
        left = n["x"] - n["w"]/2
        right = n["x"] + n["w"]/2
        top = n["y"] - n["h"]/2
        bot = n["y"] + n["h"]/2
        ok = left >= 60 and right <= 1860 and top >= 80 and bot <= 1000
        print(name, n["id"], "ok" if ok else "EDGE", left, right, top, bot)
