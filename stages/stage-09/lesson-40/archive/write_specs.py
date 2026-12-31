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
"s02.json": spec(48, "Lesson 40: Agent Trajectory Tests", "Trajectory", "Tool choice, arguments, and plan adherence", [
    node("a", "Lesson 38", "Faithfulness scored the answer", 380, 360, 600, 180, -1, "lucide:receipt", "cyan"),
    node("b", "Trajectory", "Score the path the agent took", 1000, 360, 600, 180, 8.0, "lucide:route", "orange"),
    node("c", "Tool Choice", "Which tools were called", 1570, 360, 500, 180, 18.0, "lucide:wrench", "green"),
    node("d", "Arguments", "Which order id was passed", 620, 760, 660, 180, 28.0, "lucide:list", "cyan"),
    node("e", "Plan Adherence", "Did the path follow the plan", 1320, 760, 700, 180, 36.0, "lucide:git-branch", "orange"),
], [
    {"from": "a", "to": "b", "type": "straight", "color": "orange", "t_in": 8.0},
    {"from": "b", "to": "c", "type": "straight", "color": "green", "t_in": 18.2},
    {"from": "c", "to": "d", "type": "curve", "color": "cyan", "t_in": 28.2},
    {"from": "d", "to": "e", "type": "straight", "color": "orange", "t_in": 36.2},
]),
"s04.json": spec(58, "Three Checks on the Delivery Route", "Checks", "Right stops, right address, planned order", [
    node("a", "Written Plan", "Warehouse, then customer", 960, 340, 680, 170, -1, "lucide:clipboard-list", "cyan"),
    node("b", "Tool Choice", "Cancel order is the wrong stop", 400, 760, 640, 180, 12.0, "lucide:wrench", "orange"),
    node("c", "Arguments", "A-9999 is the wrong address", 1040, 760, 620, 180, 24.0, "lucide:map-pin", "green"),
    node("d", "Plan Order", "Customer before warehouse fails", 1580, 760, 540, 180, 36.0, "lucide:git-branch", "orange"),
], [
    {"from": "a", "to": "b", "type": "curve", "color": "orange", "t_in": 12.2},
    {"from": "a", "to": "c", "type": "straight", "color": "green", "t_in": 24.2},
    {"from": "a", "to": "d", "type": "curve", "color": "orange", "t_in": 36.2},
]),
"s05.json": spec(53, "DeepEval Trajectory Test Design", "Design", "Four trajectories, a local judge, and a pytest lock", [
    node("a", "1. Four Trajectories", "Aligned, tool, argument, order", 380, 380, 600, 180, -1, "lucide:list-checks", "cyan"),
    node("b", "2. Test Case and Trace", "Tools called, expected tools, plan", 1000, 380, 640, 180, 8.0, "lucide:file-check", "orange"),
    node("c", "3. Tool Correctness", "Names, arguments, and order", 1580, 380, 560, 180, 16.0, "lucide:wrench", "green"),
    node("d", "4. Local Judge", "Arguments and plan adherence", 620, 760, 660, 180, 26.0, "lucide:scale", "cyan"),
    node("e", "5. Pytest Lock", "Six trajectory tests", 1320, 760, 620, 180, 36.0, "lucide:lock", "orange"),
], [
    {"from": "a", "to": "b", "type": "straight", "color": "orange", "t_in": 8.2},
    {"from": "b", "to": "c", "type": "straight", "color": "green", "t_in": 16.2},
    {"from": "c", "to": "d", "type": "curve", "color": "cyan", "t_in": 26.2},
    {"from": "d", "to": "e", "type": "straight", "color": "orange", "t_in": 36.2},
]),
"s12.json": spec(56, "Production Reality Check", "Production", "Score the trajectory, not only the sentence", [
    node("a", "Answer Can Look Fine", "The path can still be wrong", 430, 360, 700, 180, -1, "lucide:message-circle", "cyan"),
    node("b", "Ordering Off", "Reversed plan still scores 1.0", 1490, 360, 720, 180, 12.0, "lucide:git-branch", "orange"),
    node("c", "Separate Scores", "Tool, argument, and plan", 430, 760, 680, 180, 28.0, "lucide:list-checks", "green"),
    node("d", "Local Judge", "Same verdict on every run", 1490, 760, 700, 180, 40.0, "lucide:scale", "cyan"),
], [
    {"from": "a", "to": "b", "type": "straight", "color": "orange", "t_in": 12.2},
    {"from": "b", "to": "c", "type": "curve", "color": "green", "t_in": 28.2},
    {"from": "c", "to": "d", "type": "straight", "color": "cyan", "t_in": 40.2},
]),
"short_motion.json": spec(22, "The Agent Cancelled the Order", "Cancelled", "Tool choice, arguments, and plan adherence", [
    node("a", "Wrong Tool", "lookup order, then cancel order", 520, 560, 720, 190, -1, "lucide:wrench", "orange"),
    node("b", "DeepEval Trajectory", "Tool choice 0.5000", 1440, 560, 700, 190, 6, "lucide:route", "cyan"),
], [
    {"from": "a", "to": "b", "type": "straight", "color": "cyan", "t_in": 6.2},
]),
}
out = Path("/workspace/ai-agents-2027/lesson40/specs")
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
