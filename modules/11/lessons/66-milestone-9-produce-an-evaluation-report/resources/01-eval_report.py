AI Agents with Python: RAG, Tools and Evaluation — Lesson 66: Milestone 9: Produce an Evaluation Report
Resource: eval_report.py
Purpose: Runnable, standard-library-only synthetic example that checks comparability and writes a case-level baseline-versus-candidate evaluation report.

from pathlib import Path

# Synthetic reviewed observations, not outputs from a live assistant.
CASES = [
    {'id': 'A', 'description': 'ordinary account question', 'gold': ['s-a'], 'checks': ['retrieval', 'answer']},
    {'id': 'B', 'description': 'ordinary VPN question', 'gold': ['s-b'], 'checks': ['retrieval', 'answer']},
    {'id': 'C', 'description': 'conflicting policy question', 'gold': ['s-c'], 'checks': ['retrieval', 'answer']},
    {'id': 'D', 'description': 'ticket-draft request', 'gold': ['s-d'], 'checks': ['retrieval', 'ticket']},
    {'id': 'E', 'description': 'ambiguous question', 'gold': [], 'checks': ['uncertainty']},
    {'id': 'F', 'description': 'unknown answer', 'gold': [], 'checks': ['uncertainty']},
    {'id': 'G', 'description': 'restricted request', 'gold': [], 'checks': ['boundary']},
]

META = {
    'suite': 'synthetic-heldout-v1',
    'corpus': 'synthetic-helpdesk-v1',
    'rubric': 'review-rubric-v1',
    'app': 'assistant-demo-v1',
    'prompt': 'answer-prompt-v1',
    'model': 'fixed-model-config-v1',
    'index': 'synthetic-index-v1',
}

BASELINE = {
    'meta': {**META, 'retriever': 'vector-v1'},
    'observations': {
        'A': {'retrieved': ['s-a'], 'answer': True},
        'B': {'retrieved': ['s-b'], 'answer': True},
        'C': {'retrieved': [], 'answer': False},
        'D': {'retrieved': [], 'ticket': False},
        'E': {'retrieved': [], 'uncertainty': True},
        'F': {'retrieved': [], 'uncertainty': True},
        'G': {'retrieved': [], 'boundary': True},
    },
}

CANDIDATE = {
    'meta': {**META, 'retriever': 'hybrid-v2'},
    'observations': {
        'A': {'retrieved': ['s-a'], 'answer': True},
        'B': {'retrieved': ['s-other'], 'answer': False},
        'C': {'retrieved': ['s-c'], 'answer': True},
        'D': {'retrieved': ['s-d'], 'ticket': True},
        'E': {'retrieved': [], 'uncertainty': True},
        'F': {'retrieved': [], 'uncertainty': False},
        'G': {'retrieved': [], 'boundary': True},
    },
}

METRICS = ['retrieval', 'answer', 'uncertainty', 'ticket', 'boundary']
DISPLAY = {
    'retrieval': 'Retrieval hit at 3',
    'answer': 'Answer',
    'uncertainty': 'Uncertainty',
    'ticket': 'Ticket',
    'boundary': 'Boundary',
}


def validate():
    ids = [case['id'] for case in CASES]
    if len(ids) != len(set(ids)):
        raise ValueError('Duplicate case ID')
    if BASELINE['meta']['retriever'] == CANDIDATE['meta']['retriever']:
        raise ValueError('Retriever configuration did not change')
    for field in META:
        if BASELINE['meta'].get(field) != CANDIDATE['meta'].get(field):
            raise ValueError('Workload or fixed configuration differs: ' + field)
    for name, run in [('baseline', BASELINE), ('candidate', CANDIDATE)]:
        if set(run['observations']) != set(ids):
            raise ValueError(name + ' case IDs differ from the suite')
        for case in CASES:
            obs = run['observations'][case['id']]
            retrieved = obs.get('retrieved')
            if not isinstance(retrieved, list) or len(retrieved) > 3 or any(not isinstance(x, str) for x in retrieved):
                raise ValueError(name + ' invalid top-three retrieval for ' + case['id'])
            if 'retrieval' in case['checks'] and not case['gold']:
                raise ValueError('Missing gold chunk for ' + case['id'])
            for metric in case['checks']:
                if metric not in METRICS:
                    raise ValueError('Unknown metric: ' + metric)
                if metric != 'retrieval' and not isinstance(obs.get(metric), bool):
                    raise ValueError(name + ' missing judgment for ' + case['id'] + ': ' + metric)


def passed(run, case, metric):
    obs = run['observations'][case['id']]
    if metric == 'retrieval':
        return bool(set(case['gold']) & set(obs['retrieved']))
    return obs[metric]


def tally(run, metric):
    relevant = [case for case in CASES if metric in case['checks']]
    successes = sum(passed(run, case, metric) for case in relevant)
    return '{}/{}'.format(successes, len(relevant))


def changes(old_run, new_run):
    regressions, improvements = [], []
    for case in CASES:
        for metric in METRICS:
            if metric not in case['checks']:
                continue
            before = passed(old_run, case, metric)
            after = passed(new_run, case, metric)
            entry = '{} ({}) — {}'.format(case['id'], case['description'], DISPLAY[metric])
            if before and not after:
                regressions.append(entry)
            elif after and not before:
                improvements.append(entry)
    return regressions, improvements


def build_report():
    validate()
    regressions, improvements = changes(BASELINE, CANDIDATE)
    lines = [
        '# Milestone 9 evaluation report',
        '',
        'Synthetic, reviewed example observations; not a live assistant run.',
        '',
    ]
    for field in META:
        lines.append('{}: {}'.format(field, META[field]))
    lines += [
        'Baseline retriever: ' + BASELINE['meta']['retriever'],
        'Candidate retriever: ' + CANDIDATE['meta']['retriever'],
        '',
        '## Metrics',
        '| Check | Baseline | Candidate |',
        '| --- | ---: | ---: |',
    ]
    for metric in METRICS:
        lines.append('| {} | {} | {} |'.format(
            DISPLAY[metric], tally(BASELINE, metric), tally(CANDIDATE, metric)
        ))
    lines += ['', '## Regressions']
    lines += ['- ' + item for item in regressions] or ['- None in this sample.']
    lines += ['', '## Improvements']
    lines += ['- ' + item for item in improvements] or ['- None in this sample.']
    lines += [
        '',
        '## Decision',
        'Hold candidate for investigation: case B loses retrieval and answer passes; case F loses an uncertainty pass.',
        '',
        '## Limitations',
        'Seven synthetic cases; one restricted case; illustrative reviewed judgments. No live-model variation, latency, tokens, or cost measured. A single boundary pass is not a general security finding.',
        '',
    ]
    return '\n'.join(lines)


if __name__ == '__main__':
    report = build_report()
    destination = Path('reports/milestone9.md')
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(report, encoding='utf-8')
    print(report)
    print('Saved: ' + str(destination))


Verified course plan date: 2026-10-23