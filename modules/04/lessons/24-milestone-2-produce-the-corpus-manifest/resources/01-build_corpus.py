AI Agents with Python: RAG, Tools and Evaluation — Lesson 24: Milestone 2: Produce the Corpus Manifest
Resource: build_corpus.py
Purpose: Creates the complete fictional source files, manifest, extracted-text files, and extraction report used in the demonstration.

from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path('docs')
RAW = ROOT / 'raw'
EXTRACTED = ROOT / 'extracted'
CORPUS_ID = 'northstar-helpdesk-synthetic-v1'

SOURCES = [
    {
        'document_id': 'HD-RESET-001', 'version': '1',
        'filename': 'password-reset-v1.md',
        'title': 'Password Reset Policy', 'owner': 'Service Desk',
        'effective_date': '2025-01-01', 'classification': 'internal',
        'allowed_groups': ['all-staff'], 'lifecycle': 'superseded',
        'supersedes': None, 'conflicts_with': [],
        'text': '# Password Reset Policy\n## Reset links\nAfter verifying identity, send a password reset link that expires in 60 minutes.\n',
    },
    {
        'document_id': 'HD-RESET-001', 'version': '2',
        'filename': 'password-reset-v2.md',
        'title': 'Password Reset Policy', 'owner': 'Service Desk',
        'effective_date': '2026-09-01', 'classification': 'internal',
        'allowed_groups': ['all-staff'], 'lifecycle': 'current',
        'supersedes': 'HD-RESET-001@1',
        'conflicts_with': ['HD-BULLETIN-004@1'],
        'text': '# Password Reset Policy\n## Reset links\nAfter verifying identity, send a password reset link that expires in 15 minutes.\n',
    },
    {
        'document_id': 'HD-BULLETIN-004', 'version': '1',
        'filename': 'reset-bulletin-v1.md',
        'title': 'Password Reset Bulletin', 'owner': 'IT Operations',
        'effective_date': '2026-09-01', 'classification': 'internal',
        'allowed_groups': ['all-staff'], 'lifecycle': 'current',
        'supersedes': None, 'conflicts_with': ['HD-RESET-001@2'],
        'text': '# Password Reset Bulletin\n## Reset links\nAfter verifying identity, send a password reset link that expires in 30 minutes.\n',
    },
    {
        'document_id': 'HD-VPN-003', 'version': '1',
        'filename': 'vpn-guide-v1.md',
        'title': 'VPN Help Guide', 'owner': 'Service Desk',
        'effective_date': '2026-08-01', 'classification': 'internal',
        'allowed_groups': ['all-staff'], 'lifecycle': 'current',
        'supersedes': None, 'conflicts_with': [],
        'text': '# VPN Help Guide\n## Connection help\nOpen the approved VPN client. If the connection fails, contact the Service Desk through the approved support channel.\n',
    },
    {
        'document_id': 'HD-ACCESS-005', 'version': '1',
        'filename': 'manager-access-v1.md',
        'title': 'Manager Access Note', 'owner': 'HR Operations',
        'effective_date': '2026-08-15', 'classification': 'restricted',
        'allowed_groups': ['hr-managers'], 'lifecycle': 'current',
        'supersedes': None, 'conflicts_with': [],
        'text': '# Manager Access Note\n## Review\nA manager reviews fictional payroll-access requests before any access change.\n',
    },
    {
        'document_id': 'HD-ATTACH-006', 'version': '1',
        'filename': 'unreadable-attachment.xyz',
        'title': 'Legacy Attachment', 'owner': 'Service Desk',
        'effective_date': '2026-07-01', 'classification': 'internal',
        'allowed_groups': ['all-staff'], 'lifecycle': 'current',
        'supersedes': None, 'conflicts_with': [],
        'text': 'Synthetic attachment in an unsupported format.\n',
    },
]


def save_json(path: Path, value: object) -> None:
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')


def main() -> None:
    RAW.mkdir(parents=True, exist_ok=True)
    EXTRACTED.mkdir(parents=True, exist_ok=True)
    documents = []
    results = []
    for item in SOURCES:
        source_id = f"{item['document_id']}@{item['version']}"
        raw_path = RAW / item['filename']
        raw_path.write_text(item['text'], encoding='utf-8', newline='\n')
        source_path = raw_path.relative_to(ROOT).as_posix()
        digest = hashlib.sha256(raw_path.read_bytes()).hexdigest()
        documents.append({
            'source_id': source_id,
            'document_id': item['document_id'],
            'version': item['version'],
            'title': item['title'],
            'owner': item['owner'],
            'effective_date': item['effective_date'],
            'classification': item['classification'],
            'allowed_groups': item['allowed_groups'],
            'lifecycle': item['lifecycle'],
            'supersedes': item['supersedes'],
            'conflicts_with': item['conflicts_with'],
            'source_path': source_path,
            'sha256': digest,
        })
        result = {
            'source_id': source_id,
            'source_path': source_path,
            'sha256': digest,
            'status': 'failed',
            'extracted_path': None,
            'sections': [],
            'error': 'unsupported_format',
        }
        if raw_path.suffix.lower() == '.md':
            extracted_path = EXTRACTED / f"{item['document_id']}--{item['version']}.txt"
            text = raw_path.read_text(encoding='utf-8')
            extracted_path.write_text(text, encoding='utf-8', newline='\n')
            result.update({
                'status': 'ok',
                'extracted_path': extracted_path.relative_to(ROOT).as_posix(),
                'sections': [line.lstrip('#').strip() for line in text.splitlines()
                             if line.startswith('#')],
                'error': None,
            })
        results.append(result)
    save_json(ROOT / 'manifest.json', {'corpus_id': CORPUS_ID, 'documents': documents})
    success_count = sum(result['status'] == 'ok' for result in results)
    failure_count = len(results) - success_count
    save_json(ROOT / 'extraction_report.json', {
        'corpus_id': CORPUS_ID,
        'summary': {'sources': len(results), 'extracted': success_count, 'failed': failure_count},
        'results': results,
    })
    print(f'Wrote {len(documents)} manifest entries: {success_count} extracted, {failure_count} failed.')


if __name__ == '__main__':
    main()


Verified course plan date: 2026-10-23