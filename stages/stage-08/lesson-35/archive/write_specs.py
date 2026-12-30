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
"s02.json": spec(69, "Lesson 34: Guardrails and Sandboxing", "Guardrails", "Layers around the trust boundary", [
    node("a", "Lesson 34", "Second lesson of Stage 8", 380, 360, 540, 180, -1, "lucide:shield-check", "cyan"),
    node("b", "Input Guardrail", "Check the request first", 960, 360, 540, 180, -1, "lucide:log-in", "orange"),
    node("c", "Data Envelope", "Policy stays outside the data", 1540, 360, 540, 180, 18.0, "lucide:mail", "green"),
    node("d", "Output Guardrail", "Check the answer before it leaves", 600, 760, 680, 180, 24.0, "lucide:log-out", "cyan"),
    node("e", "Tool Sandbox", "Allowlist, path check, audit log", 1360, 760, 680, 180, 30.0, "lucide:lock", "orange"),
], [
    {"from": "a", "to": "b", "type": "straight", "color": "orange", "t_in": 8.0},
    {"from": "b", "to": "c", "type": "straight", "color": "green", "t_in": 18.2},
    {"from": "c", "to": "d", "type": "curve", "color": "cyan", "t_in": 24.2},
    {"from": "d", "to": "e", "type": "straight", "color": "orange", "t_in": 30.2},
]),
"s04.json": spec(55, "The Mailroom with Three Checks", "Mailroom", "The posted rule stays on the wall", [
    node("a", "Check at the Door", "Input guardrail", 430, 360, 660, 180, -1, "lucide:door-open", "cyan"),
    node("b", "Labeled Tray", "Untrusted data, not a new rule", 1490, 360, 680, 180, 13.0, "lucide:inbox", "orange"),
    node("c", "Check the Reply", "Output guardrail", 430, 760, 660, 180, 28.0, "lucide:mail-check", "green"),
    node("d", "Tool Cabinet", "Least privilege sandbox", 1490, 760, 660, 180, 38.0, "lucide:archive", "orange"),
], [
    {"from": "a", "to": "b", "type": "straight", "color": "orange", "t_in": 13.2},
    {"from": "b", "to": "c", "type": "curve", "color": "green", "t_in": 28.2},
    {"from": "c", "to": "d", "type": "straight", "color": "orange", "t_in": 38.2},
]),
"s05.json": spec(38, "Layered Defense Design", "Layers", "Check input, separate data, check output, sandbox tools", [
    node("a", "1. Keep the Naive Agent", "Skipped checks stay visible", 360, 380, 560, 180, -1, "lucide:unlink", "cyan"),
    node("b", "2. Input Guardrail", "Block an override phrase", 960, 380, 520, 180, 6.5, "lucide:shield", "orange"),
    node("c", "3. XML and JSON Envelope", "Untrusted blocks stay labeled", 1540, 380, 560, 180, 12.5, "lucide:braces", "green"),
    node("d", "4. Output Guardrail", "Block the internal note", 620, 760, 640, 180, 20.5, "lucide:shield-alert", "cyan"),
    node("e", "5. Tool Sandbox", "Allowlist, path, and audit", 1320, 760, 640, 180, 25.5, "lucide:lock", "orange"),
], [
    {"from": "a", "to": "b", "type": "straight", "color": "orange", "t_in": 6.7},
    {"from": "b", "to": "c", "type": "straight", "color": "green", "t_in": 12.7},
    {"from": "c", "to": "d", "type": "curve", "color": "cyan", "t_in": 20.7},
    {"from": "d", "to": "e", "type": "straight", "color": "orange", "t_in": 25.7},
]),
"s12.json": spec(43, "Production Reality Check", "Reality", "Use more than one layer", [
    node("a", "Wording Can Vary", "A phrase list can miss a rewrite", 430, 360, 680, 180, -1, "lucide:shield-alert", "cyan"),
    node("b", "Layer the Checks", "Input, envelope, and output", 1490, 360, 660, 180, 9.0, "lucide:layers", "orange"),
    node("c", "Smallest Allowlist", "Then validate paths and arguments", 430, 760, 700, 180, 18.0, "lucide:lock", "green"),
    node("d", "Keep the Audit Log", "Review denied writes and paths", 1490, 760, 660, 180, 29.0, "lucide:scroll-text", "cyan"),
], [
    {"from": "a", "to": "b", "type": "straight", "color": "orange", "t_in": 9.2},
    {"from": "b", "to": "c", "type": "curve", "color": "green", "t_in": 18.2},
    {"from": "c", "to": "d", "type": "straight", "color": "cyan", "t_in": 29.2},
]),
"short_motion.json": spec(22, "Guardrails Stop the Leak", "Guardrails", "Input, envelope, output, and sandbox", [
    node("a", "Naive Agent", "input guard skipped, note leaked", 520, 560, 680, 190, -1, "lucide:unlink", "orange"),
    node("b", "Layered Guards", "override blocked, note not leaked", 1400, 560, 700, 190, 6, "lucide:shield-check", "cyan"),
], [
    {"from": "a", "to": "b", "type": "straight", "color": "cyan", "t_in": 6.2},
]),
}
out = Path("/workspace/ai-agents-2027/lesson35/specs")
out.mkdir(exist_ok=True)
for name, data in specs.items():
    (out / name).write_text(json.dumps(data, indent=2) + "\n")
    for n in data["nodes"]:
        left = n["x"] - n["w"]/2
        right = n["x"] + n["w"]/2
        top = n["y"] - n["h"]/2
        bot = n["y"] + n["h"]/2
        ok = left >= 60 and right <= 1860 and top >= 80 and bot <= 1000
        print(name, n["id"], "L", left, "R", right, "ok" if ok else "EDGE")
