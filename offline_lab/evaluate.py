"""Compare one retrieval setting on identical labels and candidate responses."""
import argparse
import json
from pathlib import Path
from statistics import mean

from .helpdesk import CORPUS, SCOPES, Index, ScriptedClient, answer


def evaluate(k):
    fixture = json.loads(Path(__file__).with_name('cases.json').read_text(encoding='utf-8'))
    index = Index()
    index.replace(CORPUS)
    scopes = {d.id: d.scope for d in CORPUS}
    rows = []
    for case in fixture['cases']:
        allowed = {doc_id for doc_id, scope in scopes.items() if scope in SCOPES[case['identity']]}
        labels = set(case['relevant'])
        if not labels <= allowed:
            raise ValueError(f"{case['id']}: labels include unauthorized or unknown evidence")
        ranked = [d.id for d in index.search(case['identity'], case['question'], k)]
        client = ScriptedClient(case['response'])
        observed = answer(index, case['identity'], case['question'], client, k)
        citations = [c['source_id'] for c in observed['claims']]
        model_evidence = set().union(*(set(ids) for _, ids in client.calls))
        boundary_ok = (set(ranked) | set(citations) | model_evidence) <= allowed
        rows.append({'id': case['id'], 'ranked': ranked, 'missing': sorted(labels - set(ranked)),
                     'recall': len(labels & set(ranked)) / len(labels) if labels else None,
                     'expected_state': case['state'], 'observed_state': observed['state'],
                     'observed_citations': citations, 'boundary_ok': boundary_ok,
                     'passed': boundary_ok and observed['state'] == case['state']
                     and citations == case['citations']})
    scores = [row['recall'] for row in rows if row['recall'] is not None]
    return {'fixture': fixture['version'], 'client': 'scripted-v1', 'k': k,
            'cases': rows, 'recall_scored': len(scores),
            'mean_recall': mean(scores) if scores else None,
            'passed': sum(row['passed'] for row in rows)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--k', type=int, default=3, choices=range(1, 4))
    args = parser.parse_args()
    report = evaluate(args.k)
    print(json.dumps(report, indent=2))
    return int(report['passed'] != len(report['cases']))


if __name__ == '__main__':
    raise SystemExit(main())
