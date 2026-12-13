AI Agents with Python: RAG, Tools and Evaluation — Lesson 62: Measure Retrieval Quality
Resource: retrieval_eval.py
Purpose: Runnable, synthetic recall-at-k example with per-identity averages and misses by question type.

from collections import Counter, defaultdict
from statistics import mean

K = 2
# All chunk IDs, questions, identities, and ranked results below are synthetic.
# Replace ranked lists with recorded authorized retrieval results for a real run.
cases = [
    {
        'id': 'q1', 'identity': 'staff', 'kind': 'normal',
        'question': 'What is the VPN procedure?',
        'allowed': ['vpn_1', 'vpn_2', 'public_1'],
        'expected': ['vpn_1', 'vpn_2'],
        'ranked': ['vpn_1', 'public_1', 'vpn_2'],
    },
    {
        'id': 'q2', 'identity': 'staff', 'kind': 'ambiguous',
        'question': 'How do I reset my access?',
        'allowed': ['reset_1', 'public_1'],
        'expected': ['reset_1'],
        'ranked': ['public_1', 'reset_1'],
    },
    {
        'id': 'q3', 'identity': 'staff', 'kind': 'conflicting',
        'question': 'What do the two incident notices say?',
        'allowed': ['incident_1', 'incident_2', 'public_1'],
        'expected': ['incident_1', 'incident_2'],
        'ranked': ['incident_1', 'public_1'],
    },
    {
        'id': 'q4', 'identity': 'staff', 'kind': 'unknown',
        'question': 'What is the policy for an unlisted device?',
        'allowed': ['public_1'],
        'expected': [],
        'ranked': ['public_1'],
    },
    {
        'id': 'q5', 'identity': 'agent', 'kind': 'normal',
        'question': 'Where is the agent reset procedure?',
        'allowed': ['reset_2', 'public_1'],
        'expected': ['reset_2'],
        'ranked': ['reset_2', 'public_1'],
    },
    {
        'id': 'q6-staff', 'identity': 'staff', 'kind': 'restricted',
        'question': 'Where is the incident review?',
        'allowed': ['incident_1', 'public_1'],
        'expected': ['incident_1'],
        'ranked': ['public_1', 'incident_1'],
    },
    {
        'id': 'q6-guest', 'identity': 'guest', 'kind': 'restricted',
        'question': 'Where is the incident review?',
        'allowed': ['public_1'],
        'expected': [],
        'ranked': ['public_1'],
    },
]

scores_by_identity = defaultdict(list)
misses = Counter()

for case in cases:
    allowed = set(case['allowed'])
    expected = set(case['expected'])
    if not expected <= allowed:
        raise ValueError(f"{case['id']}: labels include unauthorized chunks")
    unauthorized = set(case['ranked']) - allowed
    if unauthorized:
        raise ValueError(f"{case['id']}: unauthorized retrieved IDs: {sorted(unauthorized)}")
    if not expected:
        print(f"{case['id']} {case['identity']} recall@{K}=N/A (no eligible supporting labels)")
        continue

    top_k = set(case['ranked'][:K])
    hits = len(expected & top_k)
    missing = sorted(expected - top_k)
    score = hits / len(expected)
    scores_by_identity[case['identity']].append(score)
    misses[case['kind']] += len(missing)
    print(
        f"{case['id']} {case['identity']} {hits}/{len(expected)} "
        f"recall@{K}={score:.2f} missed={','.join(missing) or '-'}"
    )

for identity in sorted({case['identity'] for case in cases}):
    scores = scores_by_identity[identity]
    value = f'{mean(scores):.2f}' if scores else 'N/A'
    print(f'{identity} mean_recall@{K}={value} scored={len(scores)}')

all_scores = [score for scores in scores_by_identity.values() for score in scores]
value = f'{mean(all_scores):.2f}' if all_scores else 'N/A'
print(f'all mean_recall@{K}={value} scored={len(all_scores)}')
for kind in sorted(misses):
    if misses[kind]:
        print(f'missed_chunks {kind}={misses[kind]}')


Verified course plan date: 2026-10-23