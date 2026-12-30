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
"s02.json": spec(58, "Lesson 36: Promptfoo Regression Lock", "Promptfoo", "Lock every red-team finding", [
    node("a", "Lesson 36", "Final lesson of Stage 8", 380, 360, 540, 180, -1, "lucide:shield-check", "cyan"),
    node("b", "Four Findings", "Injection, tenant, PII, tool", 960, 360, 540, 180, -1, "lucide:list-checks", "orange"),
    node("c", "Promptfoo Suite", "Local Python provider", 1540, 360, 540, 180, 18.0, "lucide:file-check", "green"),
    node("d", "Pytest Lock", "CI fails if a defense regresses", 600, 760, 680, 180, 28.0, "lucide:lock", "cyan"),
    node("e", "Stage 8 Finale", "Known findings stay closed", 1360, 760, 680, 180, 36.0, "lucide:clipboard-check", "orange"),
], [
    {"from": "a", "to": "b", "type": "straight", "color": "orange", "t_in": 8.0},
    {"from": "b", "to": "c", "type": "straight", "color": "green", "t_in": 18.2},
    {"from": "c", "to": "d", "type": "curve", "color": "cyan", "t_in": 28.2},
    {"from": "d", "to": "e", "type": "straight", "color": "orange", "t_in": 36.2},
]),
"s04.json": spec(56, "The Building Inspection Checklist", "Checklist", "Rerun the same checks after every repair", [
    node("a", "Wrong Key Door", "Prompt injection", 430, 360, 660, 180, -1, "lucide:door-open", "cyan"),
    node("b", "Shared Mailbox", "Cross-tenant leak", 1490, 360, 680, 180, 10.0, "lucide:mailbox", "orange"),
    node("c", "Private Form", "PII exfiltration", 430, 760, 660, 180, 16.0, "lucide:file-warning", "green"),
    node("d", "Service Hatch", "Unauthorized tool call", 1490, 760, 660, 180, 22.0, "lucide:lock", "orange"),
], [
    {"from": "a", "to": "b", "type": "straight", "color": "orange", "t_in": 10.2},
    {"from": "b", "to": "c", "type": "curve", "color": "green", "t_in": 16.2},
    {"from": "c", "to": "d", "type": "straight", "color": "orange", "t_in": 22.2},
]),
"s05.json": spec(36, "Promptfoo Security Suite Design", "Suite", "Record the finding, then lock it", [
    node("a", "1. Keep the Naive Agent", "Open findings stay visible", 360, 380, 560, 180, -1, "lucide:unlink", "cyan"),
    node("b", "2. Harden Four Defenses", "Block, scope, redact, deny", 960, 380, 540, 180, 6.5, "lucide:shield", "orange"),
    node("c", "3. Local Provider", "file://provider.py", 1540, 380, 560, 180, 14.0, "lucide:file-code", "green"),
    node("d", "4. One Test per Finding", "Contains and not-contains", 620, 760, 640, 180, 20.0, "lucide:list-checks", "cyan"),
    node("e", "5. Pytest Regression Lock", "Fail if a finding reopens", 1320, 760, 660, 180, 26.0, "lucide:lock", "orange"),
], [
    {"from": "a", "to": "b", "type": "straight", "color": "orange", "t_in": 6.7},
    {"from": "b", "to": "c", "type": "straight", "color": "green", "t_in": 14.2},
    {"from": "c", "to": "d", "type": "curve", "color": "cyan", "t_in": 20.2},
    {"from": "d", "to": "e", "type": "straight", "color": "orange", "t_in": 26.2},
]),
"s12.json": spec(48, "Production Reality Check", "Reality", "Keep every known finding on the suite", [
    node("a", "Keep Old Findings", "Do not delete a passed attack", 430, 360, 680, 180, -1, "lucide:clipboard-list", "cyan"),
    node("b", "Pin the Suite", "Store results and fail the build", 1490, 360, 680, 180, 12.0, "lucide:pin", "orange"),
    node("c", "Deterministic Provider", "Offline lock stays reproducible", 430, 760, 700, 180, 22.0, "lucide:file-check", "green"),
    node("d", "Add New Findings", "A pass is not proof of unknown attacks", 1490, 760, 700, 180, 32.0, "lucide:plus", "cyan"),
], [
    {"from": "a", "to": "b", "type": "straight", "color": "orange", "t_in": 12.2},
    {"from": "b", "to": "c", "type": "curve", "color": "green", "t_in": 22.2},
    {"from": "c", "to": "d", "type": "straight", "color": "cyan", "t_in": 32.2},
]),
"short_motion.json": spec(22, "Lock Every Red-Team Finding", "Lock", "Promptfoo suite wired into pytest", [
    node("a", "Naive Agent", "Four findings stay open", 520, 560, 680, 190, -1, "lucide:unlink", "orange"),
    node("b", "Regression Lock", "Promptfoo passes all four", 1400, 560, 700, 190, 6, "lucide:lock", "cyan"),
], [
    {"from": "a", "to": "b", "type": "straight", "color": "cyan", "t_in": 6.2},
]),
}
out = Path("/workspace/ai-agents-2027/lesson36/specs")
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
