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
  "title": "AI Agents with Python 2027 — Lesson 38: DeepEval Faithfulness and Answer Relevancy",
  "description": "Lesson 38 of AI Agents with Python 2027 continues Stage 9, Evaluation, Tracing & Reliability Engineering. It builds DeepEval answer tests in pytest for faithfulness and answer relevancy.\n\nA customer asks what the refund window is. The retrieved policy says refunds are available within 30 days of purchase. The answer says 90 days. Faithfulness is 0.0000, and answer relevancy is 1.0000, because the answer is still about refunds. Four cases are scored with a local deterministic judge: grounded, invented window, off topic, and mixed. The grounded answer scores 1.0000 on both metrics. The mixed answer scores 0.5000 on both metrics and fails the 0.75 threshold. Six pytest tests passed.\n\nChapters:\n" + "\n".join(f"{c['start']} {c['title']}" for c in chapters) + "\n\nInstructor: Emmanuel Corels, Emmanuel Corels Academy.\n",
  "tags": ["ai agents with python 2027", "deepeval", "faithfulness", "answer relevancy", "pytest", "rag evaluation", "python", "emmanuel corels academy"],
  "categoryId": "27",
  "privacyStatus": "members",
  "madeForKids": False,
  "paidPromotion": False,
  "captions": "lesson38.srt",
  "chapters": chapters,
  "pinned_comment": "Would you trust an answer that is relevant to the question but contradicts the retrieved policy? Share which score you would check first: faithfulness or answer relevancy."
}
short_script = Path("short_authoritative_script.txt").read_text().strip()
shorts = {
  "title": "Refund Answer Said 90 Days? Score Faithfulness with DeepEval (2027)",
  "description": short_script + "\n\nFull lesson on the Emmanuel Corels Academy channel: https://www.youtube.com/@emmanuelcorels\n\n#aiagents #python #deepeval #emmanuelcorelsacademy",
  "tags": ["ai agents", "python", "deepeval", "faithfulness"],
  "categoryId": "27",
  "privacyStatus": "public",
  "madeForKids": False,
  "paidPromotion": False,
  "pinned_comment": "Would you trust an answer that is relevant to the question but contradicts the retrieved policy?"
}
udemy = {
  "lecture_title": "Lesson 38: DeepEval Faithfulness and Answer Relevancy (2027)",
  "section": "Stage 9: Evaluation, Tracing & Reliability Engineering (2027)",
  "resources": ["Lesson_38_Cheat_Sheet.pdf"],
  "captions": "lesson38.vtt",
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
