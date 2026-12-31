#!/usr/bin/env python3
"""Write YouTube 4K, YouTube Short, and Udemy metadata for Lesson 46."""
import json
from pathlib import Path

BASE = Path("/workspace/ai-agents-2027/lesson46")

yt_title = "Capstone Part 1: Help-Desk Agent with Hybrid RAG & MCP Server (2027) | Lesson 46"
short_title = "Build a Help-Desk AI Agent with Hybrid RAG & MCP Server in Python (2027) #shorts"
udemy_title = "Lesson 46: Capstone Part 1 — Help-Desk Agent with Hybrid RAG & MCP (2027)"

assert len(yt_title) <= 100 and "2027" in yt_title
assert len(short_title) <= 100 and "2027" in short_title
assert len(udemy_title) <= 80 and "2027" in udemy_title and udemy_title.startswith("Lesson 46:")

chapters = [
    "00:00 Why Plain Keyword Search Breaks Help-Desk Agents",
    "00:31 Lesson 46 Overview: Capstone Part 1 (Hybrid RAG + MCP)",
    "01:18 Running the Naive Baseline",
    "01:56 Mental Model: Airport Help Desk Binder & Operations Terminal",
    "02:50 Five Capstone Architecture Decisions",
    "03:39 Walkthrough: hybrid_rag.py (BM25 + Cosine + RRF)",
    "04:49 Walkthrough: mcp_server.py (JSON-RPC 2.0 Tools)",
    "05:54 Walkthrough: agent.py (MCP Tool Orchestration)",
    "07:01 Walkthrough: app.py (FastAPI Routes)",
    "07:50 Live Demo: Hybrid RAG & MCP Server",
    "08:44 Live Demo: Escalation Ticket vs. Policy-Only Path",
    "09:38 Pause & Predict: Six Pytest Guarantees",
    "10:00 Running Pytest & Reviewing Assertions",
    "10:47 Production Reality Check",
    "11:27 Recap & Capstone Part 2 Preview"
]

yt_desc = (
    "In Lesson 46 of AI Agents with Python (2027), we launch Capstone Part 1 by assembling a working "
    "FastAPI help-desk agent that integrates Hybrid RAG (BM25 lexical search plus semantic vector cosine "
    "fused with Reciprocal Rank Fusion) and a JSON-RPC 2.0 MCP server exposing search_kb, lookup_order, "
    "and create_ticket.\n\n"
    "All source code, pytest tests, and the downloadable Commands & Explanations guide live in the course "
    "repository under stages/stage-10/lesson-46.\n\n"
    "Chapters:\n" + "\n".join(chapters) + "\n\n"
    "Enroll in the full course and explore more tutorials at https://www.emmanuelcorels.com\n"
)

short_desc = (
    "Plain keyword search misses money back and cannot look up orders or open tickets. "
    "Combine BM25 and semantic vectors with Reciprocal Rank Fusion, then wire search_kb, lookup_order, "
    "and create_ticket over a JSON-RPC 2.0 MCP server in FastAPI.\n\n"
    "Watch the full Lesson 46 walkthrough on Emmanuel Corels Academy: https://www.youtube.com/@emmanuelcorels\n"
    "#AIAgents #Python #HybridRAG #MCP #FastAPI #2027"
)

udemy_desc = (
    "Assemble Capstone Part 1: a FastAPI help-desk agent integrating Hybrid RAG (BM25 + semantic concept cosine "
    "via Reciprocal Rank Fusion) and a JSON-RPC 2.0 MCP server exposing search_kb, lookup_order, and create_ticket. "
    "Includes deterministic CLI demos, six passing pytest assertions, and the Lesson 46 Cheat Sheet PDF."
)

pinned_comment = (
    "Which fourth MCP tool would you add to this capstone help-desk agent first — get_ticket, "
    "issue_refund, or carrier_trace? Share your pick below and grab the Lesson 46 Cheat Sheet inside the course!"
)

for txt in (yt_desc, short_desc, udemy_desc, pinned_comment):
    assert "github.com" not in txt.lower(), "GitHub URL forbidden"
    assert "<" not in txt and ">" not in txt, "Angle brackets forbidden"

yt_meta_4k = {
    "title": yt_title,
    "description": yt_desc,
    "tags": ["AI Agents", "Python", "2027", "Hybrid RAG", "MCP Server", "FastAPI", "BM25", "Reciprocal Rank Fusion", "Emmanuel Corels Academy"],
    "category_id": "27",
    "privacy_status": "public",
    "playlist": "AI Agents with Python (2027)",
    "made_for_kids": False,
    "chapters": chapters,
    "pinned_comment": pinned_comment,
    "thumbnail": "thumb_16x9.jpg",
    "captions": "lesson46.srt",
}

yt_meta_short = {
    "title": short_title,
    "description": short_desc,
    "tags": ["AIAgents", "Python", "HybridRAG", "MCP", "FastAPI", "2027", "Shorts"],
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
    "resources": ["Lesson_46_Cheat_Sheet.pdf"],
    "captions": "lesson46.vtt",
}

(BASE / "yt_meta_4k.json").write_text(json.dumps(yt_meta_4k, indent=2) + "\n")
(BASE / "yt_meta_short.json").write_text(json.dumps(yt_meta_short, indent=2) + "\n")
(BASE / "udemy_meta.json").write_text(json.dumps(udemy_meta, indent=2) + "\n")
print("Metadata written:")
print("  YT 4K:", len(yt_title), yt_title)
print("  YT Short:", len(short_title), short_title)
print("  Udemy:", len(udemy_title), udemy_title)
