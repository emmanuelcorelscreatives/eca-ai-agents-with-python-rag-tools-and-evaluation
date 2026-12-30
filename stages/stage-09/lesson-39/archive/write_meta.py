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
  "title": "AI Agents with Python 2027 — Lesson 39: DeepEval Agent Trajectory and Plan Adherence",
  "description": "Lesson 39 of AI Agents with Python 2027 continues Stage 9, Evaluation, Tracing & Reliability Engineering. It builds DeepEval trajectory tests for tool choice, arguments, and plan adherence.\n\nA customer asks for a refund on order A-1042. The plan is to look up that order, then check the refund policy. The agent looks up the order and then calls cancel order. Tool choice is 0.5000, and plan adherence is 0.2500. Four recorded trajectories are scored: aligned, wrong tool, wrong argument, and wrong order. The aligned trajectory scores 1.0000 on every check. The reversed plan still scores 1.0000 on tool choice, and plan adherence is 0.0000. Six pytest tests passed.\n\nChapters:\n" + "\n".join(f"{c['start']} {c['title']}" for c in chapters) + "\n\nInstructor: Emmanuel Corels, Emmanuel Corels Academy.\n",
  "tags": ["ai agents with python 2027", "deepeval", "agent trajectory", "tool correctness", "plan adherence", "pytest", "python", "emmanuel corels academy"],
  "categoryId": "27",
  "privacyStatus": "members",
  "madeForKids": False,
  "paidPromotion": False,
  "captions": "lesson39.srt",
  "chapters": chapters,
  "pinned_comment": "Would you trust an agent whose final answer sounds right but whose tool calls left the plan? Share which score you would check first: tool choice, arguments, or plan adherence."
}
short_script = Path("short_authoritative_script.txt").read_text().strip()
shorts = {
  "title": "Agent Cancelled the Order? Score the Trajectory with DeepEval (2027)",
  "description": short_script + "\n\nFull lesson on the Emmanuel Corels Academy channel: https://www.youtube.com/@emmanuelcorels\n\n#aiagents #python #deepeval #emmanuelcorelsacademy",
  "tags": ["ai agents", "python", "deepeval", "trajectory"],
  "categoryId": "27",
  "privacyStatus": "public",
  "madeForKids": False,
  "paidPromotion": False,
  "pinned_comment": "Would you trust an agent whose final answer sounds right but whose tool calls left the plan?"
}
udemy = {
  "lecture_title": "Lesson 39: Agent Trajectory & Tool/Argument Correctness (2027)",
  "section": "Stage 9: Evaluation, Tracing & Reliability Engineering (2027)",
  "resources": ["Lesson_39_Cheat_Sheet.pdf"],
  "captions": "lesson39.vtt",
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
