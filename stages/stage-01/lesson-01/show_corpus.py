#!/usr/bin/env python3
"""Print the Lesson 1 corpus with its governance metadata (status, access, effective date)."""
import json
import textwrap
from pathlib import Path

corpus = json.loads((Path(__file__).resolve().parent / "corpus_sample.json").read_text(encoding="utf-8"))
print(corpus["corpus_name"])
print()
for d in corpus["documents"]:
    print(f"{d['doc_id']:<20} status={d['status']:<11} access={d['access']:<8} effective={d['effective_date']}")
    print(f"    {d['title']}")
    for line in textwrap.wrap(d["text"], width=120):
        print(f"    {line}")
    print()
