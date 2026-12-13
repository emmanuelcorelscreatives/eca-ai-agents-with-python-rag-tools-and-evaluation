import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from ingestion_lab.pipeline import build, extract
from ingestion_lab.samples import digest, write_corpus


class IngestionTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / 'corpus'
        write_corpus(self.root, 1)

    def manifest(self, change):
        path = self.root / 'manifest.json'
        entries = json.loads(path.read_text(encoding='utf-8'))
        change(entries)
        path.write_text(json.dumps(entries), encoding='utf-8')

    def test_real_files_to_provenance_records(self):
        report = build(self.root)
        self.assertEqual(report['counts'], {'ok': 4, 'failed': 1, 'unsupported': 1, 'unavailable': 4})
        vpn = next(r for r in report['records'] if r['source_id'] == 'vpn-policy')
        self.assertEqual(vpn['passages'], [{'heading': 'VPN requests', 'line_start': 2,
                                           'line_end': 2, 'text': 'VPN requests go through North Gate.'}])
        self.assertEqual(vpn['sha256'], digest((self.root / 'vpn.md').read_bytes()))
        security = next(r for r in report['records'] if r['source_id'] == 'security-note')
        self.assertEqual(security['audiences'], ['security'])
        self.assertEqual(security['classification'], 'restricted')
        self.assertIn('Vault Delta', security['passages'][0]['text'])
        self.assertEqual(sum(r['ingestion_eligible'] for r in report['records']), 4)

    def test_complete_replacement_removes_deleted_and_old_version(self):
        initial = build(self.root)
        next_root = self.root.parent / 'v2'
        write_corpus(next_root, 2)
        # A consumer replaces a whole report, not appends records to previous output.
        changed = build(next_root)
        old = next(r for r in initial['records'] if r['source_id'] == 'vpn-policy')
        new = next(r for r in changed['records'] if r['source_id'] == 'vpn-policy')
        self.assertEqual((old['version'], new['version']), ('1', '2'))
        self.assertNotEqual(old['sha256'], new['sha256'])
        self.assertIn('South Gate', new['passages'][0]['text'])
        self.assertNotIn('North Gate', json.dumps(changed))
        entries = json.loads((next_root / 'manifest.json').read_text())
        (next_root / 'manifest.json').write_text(json.dumps([r for r in entries if r['path'] != 'security.md']))
        # Unmanifested raw file remains on disk; it is not silently ingested.
        self.assertTrue((next_root / 'security.md').exists())
        self.assertNotIn('security-note', {r['source_id'] for r in build(next_root)['records']})

    def test_unsupported_failed_unavailable_are_not_success(self):
        rows = {r['path']: r for r in build(self.root)['records']}
        for name, status, reason in [('unsupported.docx', 'unsupported', 'unsupported_format'),
                                    ('bad-encoding.txt', 'failed', 'text_decoding_failed'),
                                    ('broken.pdf', 'unavailable', 'pdf_backend_not_enabled')]:
            with self.subTest(name=name):
                self.assertEqual((rows[name]['status'], rows[name]['reason']), (status, reason))
                self.assertFalse(rows[name]['ingestion_eligible'])
                self.assertEqual(rows[name]['passages'], [])

    def test_empty_text_requires_review(self):
        self.assertEqual(extract(b'\n  \n', '.txt'), ('review', 'no_extractable_text', []))
        self.assertEqual(extract(b'# Heading only\n', '.md'), ('review', 'no_extractable_text', []))

    def test_tamper_missing_symlink_and_size_fail_without_content(self):
        for mode in ('tamper', 'missing', 'symlink', 'oversize'):
            with self.subTest(mode=mode):
                path = self.root / 'vpn.md'
                if path.exists() or path.is_symlink():
                    path.unlink()
                if mode == 'tamper':
                    path.write_text('Changed without manifest update')
                elif mode == 'symlink':
                    path.symlink_to('security.md')
                elif mode == 'oversize':
                    path.write_bytes(b'a' * 65537)
                row = next(r for r in build(self.root)['records'] if r['source_id'] == 'vpn-policy')
                self.assertEqual(row['status'], 'failed')
                self.assertEqual(row['passages'], [])
                self.assertFalse(row['ingestion_eligible'])

    def test_manifest_validation_precedes_extraction(self):
        mutations = [lambda rows: rows.append(dict(rows[0])),
                     lambda rows: rows[0].update(path='../vpn.md'),
                     lambda rows: rows[0].update(path='/vpn.md'),
                     lambda rows: rows[1].update(audiences=['staff']),
                     lambda rows: rows[0].update(sha256='bad')]
        original = (self.root / 'manifest.json').read_bytes()
        for mutation in mutations:
            (self.root / 'manifest.json').write_bytes(original)
            self.manifest(mutation)
            with self.assertRaises(ValueError):
                build(self.root)

    def test_no_network_and_disabled_pdf_does_not_import_backend(self):
        with patch('socket.socket', side_effect=AssertionError('no network')), \
             patch('ingestion_lab.pipeline.import_module', side_effect=AssertionError('no PDF backend')):
            self.assertEqual(build(self.root)['counts']['ok'], 4)

    @unittest.skipUnless(importlib.util.find_spec('pypdf'), 'optional pypdf backend not installed; no PDF extraction evidence')
    def test_actual_pypdf_profile(self):
        report = build(self.root, enable_pdf=True)
        self.assertEqual(report['counts'], {'ok': 5, 'failed': 2, 'unsupported': 1, 'review': 2})
        rows = {r['path']: r for r in report['records']}
        self.assertIn('VPN access requires manager approval.', rows['policy.pdf']['passages'][0]['text'])
        self.assertEqual(rows['policy.pdf']['passages'][0]['page'], 1)
        self.assertEqual(rows['blank.pdf']['reason'], 'no_extractable_text_on_page')
        self.assertEqual(rows['table.pdf']['reason'], 'known_table_check_layout')
        self.assertFalse(rows['table.pdf']['ingestion_eligible'])
        self.assertEqual(rows['broken.pdf']['reason'], 'file_or_pdf_read_failed')
