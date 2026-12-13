AI Agents with Python: RAG, Tools and Evaluation — Lesson 24: Milestone 2: Produce the Corpus Manifest
Resource: verify_corpus.py
Purpose: Checks saved artifact identity, integrity, extraction outcomes, and the required example conditions without regenerating the corpus.

import hashlib
import json
from pathlib import Path

ROOT = Path('docs')
manifest = json.loads((ROOT / 'manifest.json').read_text(encoding='utf-8'))
report = json.loads((ROOT / 'extraction_report.json').read_text(encoding='utf-8'))
documents = manifest['documents']
results = report['results']
assert manifest['corpus_id'] == report['corpus_id']
assert len(documents) == len(results) == 6
by_id = {doc['source_id']: doc for doc in documents}
assert len(by_id) == len(documents), 'Duplicate source_id'
assert len({result['source_id'] for result in results}) == len(results)
assert {result['source_id'] for result in results} == set(by_id)

for doc in documents:
    assert doc['source_id'] == f"{doc['document_id']}@{doc['version']}"
    assert doc['owner'] and doc['title'] and doc['effective_date']
    assert doc['classification'] and doc['allowed_groups']
    raw = ROOT / doc['source_path']
    assert raw.is_file(), f'Missing raw file: {raw}'
    assert hashlib.sha256(raw.read_bytes()).hexdigest() == doc['sha256'], (
        f'Changed source: {raw}'
    )
    for conflicting_id in doc['conflicts_with']:
        assert conflicting_id in by_id
        assert doc['source_id'] in by_id[conflicting_id]['conflicts_with']

for result in results:
    doc = by_id[result['source_id']]
    assert result['source_path'] == doc['source_path']
    assert result['sha256'] == doc['sha256']
    if result['status'] == 'ok':
        assert result['error'] is None
        assert result['sections']
        extracted = ROOT / result['extracted_path']
        assert extracted.is_file(), f'Missing extracted file: {extracted}'
        assert extracted.read_text(encoding='utf-8') == (
            ROOT / doc['source_path']
        ).read_text(encoding='utf-8')
    else:
        assert result['status'] == 'failed'
        assert result['error'] == 'unsupported_format'
        assert result['extracted_path'] is None
        assert result['sections'] == []

old = by_id['HD-RESET-001@1']
current = by_id['HD-RESET-001@2']
bulletin = by_id['HD-BULLETIN-004@1']
restricted = by_id['HD-ACCESS-005@1']
assert old['document_id'] == current['document_id']
assert old['lifecycle'] == 'superseded'
assert current['lifecycle'] == bulletin['lifecycle'] == 'current'
assert current['supersedes'] == old['source_id']
assert current['effective_date'] == bulletin['effective_date']
assert bulletin['source_id'] in current['conflicts_with']
assert restricted['classification'] == 'restricted'
assert restricted['allowed_groups'] == ['hr-managers']
assert by_id['HD-VPN-003@1']['lifecycle'] == 'current'
assert {result['source_id'] for result in results if result['status'] == 'failed'} == {
    'HD-ATTACH-006@1'
}
assert report['summary'] == {'sources': 6, 'extracted': 5, 'failed': 1}
print('Verified 6 sources: 5 extracted, 1 failed; required examples and integrity checks passed.')


Verified course plan date: 2026-10-23