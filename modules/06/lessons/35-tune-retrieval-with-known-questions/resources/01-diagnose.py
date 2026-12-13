AI Agents with Python: RAG, Tools and Evaluation — Lesson 35: Tune Retrieval with Known Questions
Resource: diagnose.py
Purpose: Runnable, synthetic retrieval-stage inspection using Python’s standard-library regular-expression and argument-parsing facilities. ([docs.python.org](https://docs.python.org/3/library/re.html?highlight=s&utm_source=openai))

import argparse
import re
from collections import Counter

# Synthetic fixture. Manifest audience is the authoritative audience for
# this exercise; indexed audience is what the searchable index currently has.
CHUNKS = [
    {"id": "vpn-v2#lead", "text": "VPN authenticator reset", "heading": "VPN authenticator reset", "indexed_audience": "staff", "manifest_audience": "staff"},
    {"id": "vpn-v2#steps", "text": "Open Security Center and choose Reset device.", "heading": "VPN authenticator reset", "indexed_audience": "staff", "manifest_audience": "staff"},
    {"id": "taxi-v1#receipts", "text": "Taxi receipts can be claimed by staff.", "heading": "Taxi receipts", "indexed_audience": "finance", "manifest_audience": "staff"},
    {"id": "wifi-v1#setup", "text": "wifi enrollment for managed laptops.", "heading": "Wireless setup", "indexed_audience": "staff", "manifest_audience": "staff"},
    {"id": "travel-v3#overview", "text": "Premium economy, premium economy, premium economy.", "heading": "Travel overview", "indexed_audience": "staff", "manifest_audience": "staff"},
    {"id": "travel-v3#rule", "text": "Premium economy is permitted after six hours.", "heading": "Booking rule", "indexed_audience": "staff", "manifest_audience": "staff"},
]

CASES = {
    "vpn": ("Where are the VPN authenticator reset device steps?", "vpn-v2#steps"),
    "metadata": ("Can staff claim a taxi receipt?", "taxi-v1#receipts"),
    "wifi": ("How do I connect to Wi-Fi?", "wifi-v1#setup"),
    "ranking": ("When is premium economy permitted?", "travel-v3#rule"),
}


def words(text, normalize_wifi):
    text = text.lower()
    if normalize_wifi:
        text = text.replace("wi-fi", "wifi")
    return re.findall(r"[a-z0-9]+", text)


def score(query_words, passage_words, distinct):
    if distinct:
        return len(set(query_words) & set(passage_words))
    counts = Counter(passage_words)
    return sum(counts[word] for word in set(query_words))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("case", choices=CASES)
    parser.add_argument("--include-heading", action="store_true")
    parser.add_argument("--normalize-wifi", action="store_true")
    parser.add_argument("--distinct", action="store_true")
    args = parser.parse_args()
    question, expected = CASES[args.case]
    target = next((chunk for chunk in CHUNKS if chunk["id"] == expected), None)
    scope = "staff"  # Fixed trusted identity for this synthetic exercise.
    print(f"case: {args.case}")
    print(f"question: {question}")
    print(f"expected: {expected}")
    print(f"indexed: {'yes' if target else 'no'}")
    if target:
        print(f"manifest audience: {target['manifest_audience']}")
        print(f"indexed audience: {target['indexed_audience']}")
        print(f"eligible for staff: {'yes' if target['indexed_audience'] == scope else 'no'}")
    query_words = words(question, args.normalize_wifi)
    print(f"query tokens: {query_words}")
    candidates = []
    for chunk in CHUNKS:
        if chunk["indexed_audience"] != scope:
            continue  # Never print excluded passage text or rank it.
        searchable = chunk["text"]
        if args.include_heading and chunk["id"] == "vpn-v2#steps":
            searchable = chunk["heading"] + ": " + searchable
        value = score(query_words, words(searchable, args.normalize_wifi), args.distinct)
        if value:
            candidates.append((value, chunk["id"]))
    candidates.sort(key=lambda item: (-item[0], item[1]))
    print("authorized candidates:")
    for value, chunk_id in candidates[:3]:
        print(f"  {chunk_id} score={value}")
    print(f"top 1: {candidates[0][1] if candidates else 'none'}")


if __name__ == "__main__":
    main()


Verified course plan date: 2026-10-23