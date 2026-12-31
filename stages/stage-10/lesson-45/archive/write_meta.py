#!/usr/bin/env python3
"""Write YouTube 4K, YouTube Short, and Udemy metadata for Lesson 45."""
import json
from pathlib import Path

BASE = Path("/workspace/ai-agents-2027/lesson45")

yt_title = "Cost-Aware Model Routing & Budget Alerts in Python (2027) | Lesson 45"
short_title = "Cut AI Agent Costs 70% with Model Routing & Budget Alerts (2027) #shorts"
udemy_title = "Cost-Aware Model Routing (Small vs. Frontier Models) & Budget Alerts (2027)"

assert len(yt_title) <= 100 and "2027" in yt_title
assert len(short_title) <= 100 and "2027" in short_title
assert len(udemy_title) <= 80 and "2027" in udemy_title

chapters = [
    "00:00 The Naive Budget Burn Problem",
    "00:27 Lesson 45 Overview: Cost-Aware Routing & Budget Alerts",
    "01:19 Running the Naive Baseline ($0.120 Spend)",
    "01:57 Mental Model: Clinic Triage Desk & Prepaid Power Meter",
    "02:41 Five Cost-Routing Architecture Decisions",
    "03:27 Walkthrough: pricing.py & classifier.py",
    "04:23 Walkthrough: budget.py (70% Warning & 100% Exceeded)",
    "05:18 Walkthrough: app.py (Downgrade vs. HTTP 402 Block)",
    "06:09 Live Demo: 70% Cost Savings with Model Routing",
    "06:58 Live Demo: Warning Alerts, Downgrade & 402 Block",
    "08:10 Pause & Predict: Six Pytest Assertions",
    "08:30 Running Pytest & Reviewing All Six Guarantees",
    "09:16 Production Reality Check",
    "10:00 Recap & Next Lesson Preview",
]

yt_desc = (
    "In Lesson 45 of AI Agents with Python (2027), we build a cost-aware model router and per-tenant budget guard "
    "in FastAPI so easy lookups hit mini-2027 ($0.002) while complex disputes reserve frontier-2027 ($0.030). "
    "You will see how to cut spend by 70%, trigger warning alerts at 70% of a tenant cap, downgrade frontier calls "
    "when only the small model fits, and return HTTP 402 once the budget is exhausted.\n\n"
    "All source code, tests, and the downloadable Commands & Explanations guide live in the course repository "
    "under stages/stage-10/lesson-45.\n\n"
    "Chapters:\n" + "\n".join(chapters) + "\n\n"
    "Enroll in the full course and explore more tutorials at https://www.emmanuelcorels.com\n"
)

short_desc = (
    "Sending every simple lookup to your frontier model burns your pilot budget fast. "
    "Route easy questions to mini-2027 ($0.002), reserve frontier-2027 ($0.030) for complex disputes, "
    "alert at 70% spend, downgrade before overflow, and return HTTP 402 when exhausted.\n\n"
    "Watch the full Lesson 45 walkthrough on Emmanuel Corels Academy: https://www.youtube.com/@emmanuelcorels\n"
    "#AIAgents #Python #LLM #ModelRouting #FastAPI #2027"
)

udemy_desc = (
    "Build a cost-aware model router and per-tenant budget guard for your FastAPI pilot service. "
    "Route simple lookups to mini-2027 ($0.002) and complex disputes to frontier-2027 ($0.030), "
    "cutting spend by 70%, emitting warning alerts at 70% of the cap, downgrading frontier requests "
    "when only the small model fits, and blocking exhausted tenants with HTTP 402. "
    "Includes the Lesson 45 Cheat Sheet PDF and six passing pytest assertions."
)

pinned_comment = (
    "Quick check: in your own pilot service, would you downgrade a complex request to a small model "
    "when budget runs low, or return HTTP 402 strictly? Share your reasoning below — and grab the "
    "Lesson 45 Cheat Sheet and full Commands Guide inside the course!"
)

for txt in (yt_desc, short_desc, udemy_desc, pinned_comment):
    assert "github.com" not in txt.lower(), "GitHub URL forbidden"
    assert "<" not in txt and ">" not in txt, "Angle brackets forbidden"

youtube_meta = {
    "title": yt_title,
    "description": yt_desc,
    "tags": ["AI Agents", "Python", "2027", "Model Routing", "LLM Cost Optimization", "FastAPI", "Budget Alerts", "Small vs Frontier Models", "Emmanuel Corels Academy"],
    "category_id": "27",
    "privacy_status": "public",
    "playlist": "AI Agents with Python (2027)",
    "made_for_kids": False,
    "chapters": chapters,
    "pinned_comment": pinned_comment,
    "thumbnail": "thumb_16x9.jpg",
    "captions": "lesson45.srt",
}

short_meta = {
    "title": short_title,
    "description": short_desc,
    "tags": ["AIAgents", "Python", "ModelRouting", "LLM", "FastAPI", "2027", "Shorts"],
    "category_id": "27",
    "privacy_status": "public",
    "made_for_kids": False,
    "pinned_comment": pinned_comment,
    "thumbnail": "thumb_9x16.jpg",
}

udemy_meta = {
    "title": udemy_title,
    "lecture_title": udemy_title,
    "section": "Stage 10: Restricted Pilot Deployment & End-to-End Capstone (2027)",
    "section_number": 10,
    "description": udemy_desc,
    "resources": ["Lesson_45_Cheat_Sheet.pdf"],
    "captions": "lesson45.vtt",
}

(BASE / "youtube_meta.json").write_text(json.dumps(youtube_meta, indent=2) + "\n")
(BASE / "short_meta.json").write_text(json.dumps(short_meta, indent=2) + "\n")
(BASE / "udemy_meta.json").write_text(json.dumps(udemy_meta, indent=2) + "\n")
print("Metadata written:")
print("  YT 4K:", len(yt_title), yt_title)
print("  YT Short:", len(short_title), short_title)
print("  Udemy:", len(udemy_title), udemy_title)
