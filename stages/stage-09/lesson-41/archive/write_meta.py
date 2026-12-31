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
  "title": "AI Agents with Python 2027 — Lesson 41: Latency & Token Cost Budgets and Prompt Caching",
  "description": "Lesson 41 of AI Agents with Python 2027 continues Stage 9, Evaluation, Tracing & Reliability Engineering. It builds a cost and latency budget report and a local prompt cache.\n\nA refund agent answers a question about order A-1042. The slow recorded run takes 1650 milliseconds, above the 1200 millisecond latency budget, while its cost still passes. The expensive run finishes in 1100 milliseconds, and its token cost is 0.004200 dollars, above the 0.002000 dollar cost budget. The cold run costs 0.001080 dollars. The warm cached run costs 0.000465 dollars. Cache savings are 0.000615 dollars. The first cache lookup misses, the second lookup of the same prefix hits, and a changed prefix misses. Six pytest tests passed.\n\nChapters:\n" + "\n".join(f"{c['start']} {c['title']}" for c in chapters) + "\n\nInstructor: Emmanuel Corels, Emmanuel Corels Academy.\n",
  "tags": ["ai agents with python 2027", "latency budget", "token cost", "prompt caching", "python", "emmanuel corels academy"],
  "categoryId": "27",
  "privacyStatus": "members",
  "madeForKids": False,
  "paidPromotion": False,
  "captions": "lesson41.srt",
  "chapters": chapters,
  "pinned_comment": "Would you fail a run that is cheap but slower than the latency budget? Share how you set latency and token cost limits."
}
short_script = Path("short_authoritative_script.txt").read_text().strip()
shorts = {
  "title": "Cheap but Too Slow? Set Latency and Token Cost Budgets (2027)",
  "description": short_script + "\n\nFull lesson on the Emmanuel Corels Academy channel: https://www.youtube.com/@emmanuelcorels\n\n#aiagents #python #promptcaching #emmanuelcorelsacademy",
  "tags": ["ai agents", "python", "prompt caching", "token cost"],
  "categoryId": "27",
  "privacyStatus": "public",
  "madeForKids": False,
  "paidPromotion": False,
  "pinned_comment": "Would you fail a run that is cheap but slower than the latency budget?"
}
udemy = {
  "lecture_title": "Lesson 41: Latency & Token Cost Budgets and Prompt Caching (2027)",
  "section": "Stage 9: Evaluation, Tracing & Reliability Engineering (2027)",
  "resources": ["Lesson_41_Cheat_Sheet.pdf"],
  "captions": "lesson41.vtt",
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
