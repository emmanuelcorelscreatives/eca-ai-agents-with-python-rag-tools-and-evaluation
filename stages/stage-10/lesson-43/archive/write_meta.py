import json
from pathlib import Path

def ts(sec):
    sec = int(sec)
    return f"{sec // 60}:{sec % 60:02d}"

timings = json.loads(Path("audio/scene_timings.json").read_text())
if isinstance(timings, dict):
    timings = timings["scenes"]
chapters = []
for s in timings:
    chapters.append({"start": "0:00" if s["id"] == "s01" else ts(s["start"]), "title": s["title"]})

yt4 = {
  "title": "AI Agents with Python 2027 — Lesson 43: Typed FastAPI Streaming Service with Health Checks",
  "description": "Lesson 43 of AI Agents with Python 2027 opens Stage 10, Restricted Pilot Deployment & End-to-End Capstone. It packages the refund agent behind a typed FastAPI streaming service with health checks.\n\nThe script prints no, the window is 30 days, but it has no health check, no typed request, and no streaming. GET /health returns status 200, status ok, and service refund-agent. An empty question returns status 422, string_too_short. The typed ask returns status 200, answer no, the window is 30 days, and source refund-agent. The stream returns six chunks that join to the same answer. Six pytest tests passed.\n\nChapters:\n" + "\n".join(f"{c['start']} {c['title']}" for c in chapters) + "\n\nInstructor: Emmanuel Corels, Emmanuel Corels Academy.\n",
  "tags": ["ai agents with python 2027", "fastapi streaming", "typed api", "health checks", "python", "emmanuel corels academy"],
  "categoryId": "27",
  "privacyStatus": "members",
  "madeForKids": False,
  "paidPromotion": False,
  "captions": "lesson43.srt",
  "chapters": chapters,
  "pinned_comment": "Would you ship an agent that prints the right answer but has no health check and no typed request? Share how your service exposes health and streaming."
}
short_script = Path("short_authoritative_script.txt").read_text().strip()
shorts = {
  "title": "No Health Check? Package the Agent as a Typed FastAPI Service (2027)",
  "description": short_script + "\n\nFull lesson on the Emmanuel Corels Academy channel: https://www.youtube.com/@emmanuelcorels\n\n#aiagents #python #fastapi #emmanuelcorelsacademy",
  "tags": ["ai agents", "python", "fastapi", "streaming service"],
  "categoryId": "27",
  "privacyStatus": "public",
  "madeForKids": False,
  "paidPromotion": False,
  "pinned_comment": "Would you expose an agent without a health check?"
}
udemy = {
  "lecture_title": "Lesson 43: Typed FastAPI Streaming Service with Health Checks (2027)",
  "section": "Stage 10: Restricted Pilot Deployment & End-to-End Capstone (2027)",
  "resources": ["Lesson_43_Cheat_Sheet.pdf"],
  "captions": "lesson43.vtt",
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
