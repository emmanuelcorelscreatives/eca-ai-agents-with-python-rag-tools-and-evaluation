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
  "title": "AI Agents with Python 2027 — Lesson 42: CI Quality Gates, A/B Regression & API Fallback",
  "description": "Lesson 42 of AI Agents with Python 2027 finishes Stage 9, Evaluation, Tracing & Reliability Engineering. It builds a CI gate that blocks regressions.\n\nPrompt A passed 4 of 4 and scored 1.00. Prompt B passed 3 of 4 and scored 0.75, because the late-refund case changed to yes, a refund is still allowed, while the window is 30 days. The regression is late-refund. The CI gate prints FAIL and exits with code 1. Without a fallback, the simulated API outage exits with code 1. With the fallback, the status is degraded, the source is cache, and the answer is yes, within 30 days. Six pytest tests passed.\n\nChapters:\n" + "\n".join(f"{c['start']} {c['title']}" for c in chapters) + "\n\nInstructor: Emmanuel Corels, Emmanuel Corels Academy.\n",
  "tags": ["ai agents with python 2027", "ci quality gate", "ab regression testing", "graceful degradation", "python", "emmanuel corels academy"],
  "categoryId": "27",
  "privacyStatus": "members",
  "madeForKids": False,
  "paidPromotion": False,
  "captions": "lesson42.srt",
  "chapters": chapters,
  "pinned_comment": "Would you block a prompt change that keeps three answers correct and fails one important case? Share how your CI gate compares prompt A with prompt B."
}
short_script = Path("short_authoritative_script.txt").read_text().strip()
shorts = {
  "title": "Regression Blocked? CI Quality Gates for Prompt A/B Tests (2027)",
  "description": short_script + "\n\nFull lesson on the Emmanuel Corels Academy channel: https://www.youtube.com/@emmanuelcorels\n\n#aiagents #python #qualitygates #emmanuelcorelsacademy",
  "tags": ["ai agents", "python", "ci quality gate", "regression testing"],
  "categoryId": "27",
  "privacyStatus": "public",
  "madeForKids": False,
  "paidPromotion": False,
  "pinned_comment": "Would you block a prompt change that fails one important case?"
}
udemy = {
  "lecture_title": "Lesson 42: CI Quality Gates, Prompt/Model A/B Regression Testing & Graceful Degradation Under API Outages (2027)",
  "section": "Stage 9: Evaluation, Tracing & Reliability Engineering (2027)",
  "resources": ["Lesson_42_Cheat_Sheet.pdf"],
  "captions": "lesson42.vtt",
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
