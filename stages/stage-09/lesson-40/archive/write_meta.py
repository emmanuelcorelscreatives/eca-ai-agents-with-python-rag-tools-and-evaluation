import json
from pathlib import Path

def ts(sec):
    sec = int(sec)
    return f"{sec // 60}:{sec % 60:02d}"

timings = json.loads(Path("audio/scene_timings.json").read_text())["scenes"]
chapters = []
for s in timings:
    chapters.append({"start": "0:00" if s["id"] == "s01" else ts(s["start"]), "title": s["title"]})

yt4 = {
  "title": "AI Agents with Python 2027 — Lesson 40: OpenTelemetry GenAI Tracing and Sanitized Logs",
  "description": "Lesson 40 of AI Agents with Python 2027 continues Stage 9, Evaluation, Tracing & Reliability Engineering. It builds traced agent spans with sanitized logs.\n\nA customer asks for a refund on order A-1042. The message also includes an email address, a phone number, and a card number. The naive log keeps all three. The sanitized log replaces them with [REDACTED_EMAIL], [REDACTED_PHONE], and [REDACTED_CARD], and it keeps order A-1042. OpenTelemetry records four spans: invoke_agent refund-agent, chat local-mock, execute_tool lookup_order, and execute_tool check_refund_policy. The raw chat span keeps the email in gen_ai.input.messages. The sanitized chat span redacts it, and the tool names stay. Six pytest tests passed.\n\nChapters:\n" + "\n".join(f"{c['start']} {c['title']}" for c in chapters) + "\n\nInstructor: Emmanuel Corels, Emmanuel Corels Academy.\n",
  "tags": ["ai agents with python 2027", "opentelemetry", "genai tracing", "sanitized logs", "pii", "python", "emmanuel corels academy"],
  "categoryId": "27",
  "privacyStatus": "members",
  "madeForKids": False,
  "paidPromotion": False,
  "captions": "lesson40.srt",
  "chapters": chapters,
  "pinned_comment": "Would you store an agent trace that still contains the customer's email? Share whether you would sanitize the log, the span, or both."
}
short_script = Path("short_authoritative_script.txt").read_text().strip()
shorts = {
  "title": "Email in the Log? Trace the Agent with OpenTelemetry (2027)",
  "description": short_script + "\n\nFull lesson on the Emmanuel Corels Academy channel: https://www.youtube.com/@emmanuelcorels\n\n#aiagents #python #opentelemetry #emmanuelcorelsacademy",
  "tags": ["ai agents", "python", "opentelemetry", "tracing"],
  "categoryId": "27",
  "privacyStatus": "public",
  "madeForKids": False,
  "paidPromotion": False,
  "pinned_comment": "Would you store an agent trace that still contains the customer's email?"
}
udemy = {
  "lecture_title": "Lesson 40: OpenTelemetry GenAI Tracing & Sanitized Logs (2027)",
  "section": "Stage 9: Evaluation, Tracing & Reliability Engineering (2027)",
  "resources": ["Lesson_40_Cheat_Sheet.pdf"],
  "captions": "lesson40.vtt",
  "free_preview": False
}
Path("yt_meta_4k.json").write_text(json.dumps(yt4, indent=2, ensure_ascii=False) + "\n")
Path("yt_meta_short.json").write_text(json.dumps(shorts, indent=2, ensure_ascii=False) + "\n")
Path("udemy_meta.json").write_text(json.dumps(udemy, indent=2, ensure_ascii=False) + "\n")
print("4k", len(yt4["title"]), yt4["title"])
print("short", len(shorts["title"]), shorts["title"])
print("udemy", len(udemy["lecture_title"]), udemy["lecture_title"])
for c in chapters:
    print(c["start"], c["title"])
