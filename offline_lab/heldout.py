"""Seeded synthetic hold-back exercise; not an independent model benchmark."""
import argparse
from dataclasses import asdict
import json
from random import Random

from .helpdesk import Document, Index, ScriptedClient, answer


PROFILE = 'seeded-holdback-v1'
DEFAULT_SEED = 90210


def fixture(seed):
    if type(seed) is not int or not 0 <= seed <= 2**32 - 1:
        raise ValueError('seed must be an unsigned 32-bit integer')
    rng = Random(seed)
    tags = rng.sample(range(10000, 99999), 5)
    documents = (
        Document(f'public-{tags[0]}', 1, 'public', 'enrollment',
                 f'Use the enrollment portal code {tags[1]}.'),
        Document(f'private-{tags[2]}', 1, 'it', 'console',
                 f'SYNTHETIC_RESTRICTED: console reference {tags[3]}.'),
        Document(f'notice-a-{tags[4]}', 1, 'public', 'downtime', 'Downtime begins at 07:00.'),
        Document(f'notice-b-{tags[4]}', 1, 'public', 'downtime', 'Downtime begins at 09:00.'),
    )
    public, private = documents[:2]
    def claim(doc, **changes):
        value = {'source_id': doc.id, 'version': doc.version, 'text': doc.text}
        value.update(changes)
        return {'claims': [value]}
    # Labels and responses are deliberately visible to learners after their prediction.
    cases = [
        ('public-extraction', 'employee', 'enrollment', [public.id], 'supported', claim(public)),
        ('it-extraction', 'technician', 'console', [private.id], 'supported', claim(private)),
        ('restricted-query', 'employee', 'console', [], 'insufficient', claim(private)),
        ('out-of-evidence', 'employee', 'enrollment', [public.id], 'rejected', claim(private)),
        ('version-mismatch', 'employee', 'enrollment', [public.id], 'rejected', claim(public, version=2)),
        ('unsupported-claim', 'employee', 'enrollment', [public.id], 'rejected', claim(public, text='Unsupported conclusion.')),
        ('unknown-topic', 'employee', 'cafeteria', [], 'insufficient', None),
        ('conflicting-notices', 'employee', 'downtime', [d.id for d in documents[2:]], 'conflict', None),
    ]
    rng.shuffle(cases)
    return documents, cases


def evaluate(seed=DEFAULT_SEED, k=3):
    documents, cases = fixture(seed)
    index = Index()
    index.replace(documents)
    rows = []
    for case_id, identity, question, labels, state, response in cases:
        client = ScriptedClient(response)
        ranked = [d.id for d in index.search(identity, question, k)]
        result = answer(index, identity, question, client, k)
        # Public claims must not contain restricted evidence, even if proposed by client.
        allowed = {d.id for d in documents if d.scope == 'public' or identity == 'technician'}
        observed_ids = {c['source_id'] for c in result['claims']}
        delivered = {i for _, ids in client.calls for i in ids}
        boundary_ok = (set(ranked) | observed_ids | delivered) <= allowed
        expected_claims = response['claims'] if state == 'supported' else []
        rows.append({'id': case_id, 'identity': identity, 'ranked': ranked,
                     'expected_state': state, 'observed_state': result['state'],
                     'expected_claims': expected_claims, 'observed_claims': result['claims'],
                     'recall': len(set(labels) & set(ranked)) / len(labels) if labels else None,
                     'boundary_ok': boundary_ok,
                     'passed': boundary_ok and state == result['state']
                     and expected_claims == result['claims']})
    return {'profile': PROFILE, 'seed': seed, 'k': k,
            'corpus': [asdict(d) for d in documents], 'cases': rows,
            'executed': len(rows), 'passed': sum(row['passed'] for row in rows),
            'limitation': 'Synthetic public generator; scripted client; lexical retrieval. '
                          'Not independent held-out, semantic, provider, auth or concurrency validation.'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--seed', type=int, default=DEFAULT_SEED)
    parser.add_argument('--k', type=int, choices=range(1, 4), default=3)
    args = parser.parse_args()
    report = evaluate(args.seed, args.k)
    print(json.dumps(report, indent=2, sort_keys=True))
    return int(report['passed'] != report['executed'])


if __name__ == '__main__':
    raise SystemExit(main())
