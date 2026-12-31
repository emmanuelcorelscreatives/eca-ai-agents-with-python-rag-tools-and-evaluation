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
  "title": "AI Agents with Python 2027 — Lesson 44: Rate Limits, Circuit Breakers & Graceful Degradation",
  "description": "Lesson 44 of AI Agents with Python 2027 continues Stage 10, Restricted Pilot Deployment & End-to-End Capstone. It adds runtime rate limits, circuit breakers, retries, and fallback responses inside the FastAPI service.\n\nFour unprotected requests return status 200. Alpha request 3 returns status 429. Beta still returns status 200. Two failed requests open the circuit, and the blocked request returns please try again shortly with attempts 0. After the cooldown, a half-open probe closes the circuit. The flaky request succeeds on attempt 2 after a delay of 0.25. Six pytest tests passed.\n\nChapters:\n" + "\n".join(f"{c['start']} {c['title']}" for c in chapters) + "\n\nInstructor: Emmanuel Corels, Emmanuel Corels Academy.\n",
  "tags": ["ai agents with python 2027", "rate limits", "circuit breaker", "retry backoff", "python", "emmanuel corels academy"],
  "categoryId": "27",
  "privacyStatus": "members",
  "madeForKids": False,
  "paidPromotion": False,
  "captions": "lesson44.srt",
  "chapters": chapters,
  "pinned_comment": "Would you let one tenant spend every model call while a failing dependency keeps getting retried? Share how your service rate-limits and opens the circuit."
}
short_script = Path("short_authoritative_script.txt").read_text().strip()
shorts = {
  "title": "Nothing Said No? Rate Limits and Circuit Breakers for Agents (2027)",
  "description": short_script + "\n\nFull lesson on the Emmanuel Corels Academy channel: https://www.youtube.com/@emmanuelcorels\n\n#aiagents #python #ratelimits #emmanuelcorelsacademy",
  "tags": ["ai agents", "python", "rate limits", "circuit breaker"],
  "categoryId": "27",
  "privacyStatus": "public",
  "madeForKids": False,
  "paidPromotion": False,
  "pinned_comment": "Would you let a burst keep calling a failing model?"
}
udemy = {
  "lecture_title": "Lesson 44: Rate Limits, Circuit Breakers & Graceful Degradation (2027)",
  "section": "Stage 10: Restricted Pilot Deployment & End-to-End Capstone (2027)",
  "resources": ["Lesson_44_Cheat_Sheet.pdf"],
  "captions": "lesson44.vtt",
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
