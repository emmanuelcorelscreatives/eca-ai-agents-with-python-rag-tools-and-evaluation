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
"s02.json": spec(48, "Lesson 43: Typed FastAPI Streaming Service", "FastAPI", "Health checks, typed requests, and streamed answers", [
    node("a", "Lesson 42", "CI gate blocked a regression", 380, 360, 620, 180, -1, "lucide:shield-check", "cyan"),
    node("b", "Typed Service", "A stable way to call the agent", 1040, 360, 680, 180, 8.0, "lucide:server", "orange"),
    node("c", "Health Check", "Status ok, service refund-agent", 1620, 360, 560, 180, 16.0, "lucide:heart-pulse", "green"),
    node("d", "Typed Ask", "Empty question returns 422", 640, 760, 680, 180, 26.0, "lucide:file-check", "cyan"),
    node("e", "Streaming", "Six chunks, same answer", 1360, 760, 680, 180, 34.0, "lucide:waves", "orange"),
], [
    {"from": "a", "to": "b", "type": "straight", "color": "orange", "t_in": 8.0},
    {"from": "b", "to": "c", "type": "straight", "color": "green", "t_in": 16.2},
    {"from": "c", "to": "d", "type": "curve", "color": "cyan", "t_in": 26.2},
    {"from": "d", "to": "e", "type": "straight", "color": "orange", "t_in": 34.2},
]),
"s04.json": spec(38, "A Service Counter and a Kitchen Ticket", "Counter", "Health sign, order form, and parts sent early", [
    node("a", "Script Answer", "Correct, but no counter", 400, 360, 640, 180, -1, "lucide:terminal", "cyan"),
    node("b", "Health Sign", "The kitchen is open", 1100, 360, 620, 180, 8.0, "lucide:heart-pulse", "green"),
    node("c", "Order Form", "The question cannot be empty", 1620, 360, 560, 180, 16.0, "lucide:clipboard-list", "orange"),
    node("d", "Streamed Dish", "One part at a time", 960, 760, 720, 180, 24.0, "lucide:waves", "cyan"),
], [
    {"from": "a", "to": "b", "type": "straight", "color": "green", "t_in": 8.2},
    {"from": "b", "to": "c", "type": "straight", "color": "orange", "t_in": 16.2},
    {"from": "b", "to": "d", "type": "curve", "color": "cyan", "t_in": 24.2},
]),
"s05.json": spec(43, "Five Design Decisions", "Design", "Same answer, typed contract, health, and stream", [
    node("a", "1. Shared Answer", "Script and service use one rule", 380, 380, 640, 180, -1, "lucide:message-circle", "cyan"),
    node("b", "2. Typed Models", "Question, answer, and health", 1040, 380, 640, 180, 7.0, "lucide:file-check", "orange"),
    node("c", "3. Health Route", "GET /health returns ok", 1620, 380, 560, 180, 14.0, "lucide:heart-pulse", "green"),
    node("d", "4. Typed Ask", "Empty question returns 422", 640, 760, 680, 180, 22.0, "lucide:shield-check", "cyan"),
    node("e", "5. Stream Route", "Yield the answer word by word", 1360, 760, 700, 180, 30.0, "lucide:waves", "orange"),
], [
    {"from": "a", "to": "b", "type": "straight", "color": "orange", "t_in": 7.2},
    {"from": "b", "to": "c", "type": "straight", "color": "green", "t_in": 14.2},
    {"from": "c", "to": "d", "type": "curve", "color": "cyan", "t_in": 22.2},
    {"from": "d", "to": "e", "type": "straight", "color": "orange", "t_in": 30.2},
]),
"s12.json": spec(45, "Production Reality Check", "Production", "A correct script is not yet a service", [
    node("a", "Right Answer", "The script can still lack a contract", 430, 360, 720, 180, -1, "lucide:terminal", "cyan"),
    node("b", "Health First", "Check readiness before traffic", 1490, 360, 700, 180, 4.0, "lucide:heart-pulse", "green"),
    node("c", "Typed Request", "Reject an empty question", 430, 760, 680, 180, 8.0, "lucide:file-check", "orange"),
    node("d", "Same Streamed Text", "Chunks must equal the answer", 1490, 760, 720, 180, 12.0, "lucide:waves", "cyan"),
], [
    {"from": "a", "to": "b", "type": "straight", "color": "green", "t_in": 4.2},
    {"from": "b", "to": "c", "type": "curve", "color": "orange", "t_in": 8.2},
    {"from": "c", "to": "d", "type": "straight", "color": "cyan", "t_in": 12.2},
]),
"short_motion.json": spec(22, "Script Answer, No Service", "Service", "Health check, typed ask, and six streamed chunks", [
    node("a", "Health OK", "status ok, refund-agent", 520, 560, 700, 190, -1, "lucide:heart-pulse", "green"),
    node("b", "Six Chunks", "no, the window is 30 days", 1440, 560, 720, 190, 6, "lucide:waves", "cyan"),
], [
    {"from": "a", "to": "b", "type": "straight", "color": "cyan", "t_in": 6.2},
]),
}
out = Path("/workspace/ai-agents-2027/lesson43/specs")
out.mkdir(exist_ok=True)
for name, data in specs.items():
    (out / name).write_text(json.dumps(data, indent=2) + "\n")
    print("wrote", name)
