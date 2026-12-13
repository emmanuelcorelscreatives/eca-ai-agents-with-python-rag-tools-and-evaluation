import hashlib
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from offline_lab.heldout import DEFAULT_SEED, evaluate, fixture
from offline_lab.handover import build
from offline_lab.verify_package import verify

ROOT = Path(__file__).resolve().parents[2]
CHECKER = ROOT / 'modules/15/lessons/90-project-1-present-and-hand-over-the-assistant/practice/handover/check_package.py'


class SeededExerciseTests(unittest.TestCase):
    def test_seed_replays_without_changing_controlled_fixtures(self):
        controlled = (ROOT / 'offline_lab/cases.json').read_bytes()
        for seed in [0, DEFAULT_SEED, 2**32-1]:
            with self.subTest(seed=seed):
                report = evaluate(seed)
                self.assertEqual(report, evaluate(seed))
                self.assertEqual((report['executed'], report['passed']), (8, 8))
                self.assertTrue(all(c['boundary_ok'] for c in report['cases']))
                self.assertEqual(len([c for c in report['cases'] if c['recall'] is not None]), 6)
        self.assertNotEqual(fixture(0)[0], fixture(DEFAULT_SEED)[0])
        self.assertEqual((ROOT / 'offline_lab/cases.json').read_bytes(), controlled)

    def test_holdback_is_separate_and_retains_conflict_regression(self):
        report = evaluate(k=1)
        self.assertEqual(report['passed'], 7)
        self.assertEqual([c['id'] for c in report['cases'] if not c['passed']], ['conflicting-notices'])
        self.assertIn('Not independent', report['limitation'])

    def test_builder_rejects_source_output_before_writing(self):
        with self.assertRaisesRegex(ValueError, 'outside'):
            build(ROOT / 'must-not-create')
        self.assertFalse((ROOT / 'must-not-create').exists())

    def test_invalid_seed_and_no_network(self):
        for seed in [-1, 2**32, True, '123']:
            with self.assertRaises(ValueError):
                fixture(seed)
        with patch('socket.socket', side_effect=AssertionError('offline only')):
            self.assertEqual(evaluate()['passed'], 8)


class PackageTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        (self.root / 'handover').mkdir()
        roles = ['application', 'dependencies', 'ingestion', 'corpus', 'tests', 'evaluation', 'approval', 'operations']
        self.items = [{'role': r, 'path': r + '.txt'} for r in roles]
        for item in self.items:
            (self.root / item['path']).write_text('Synthetic ' + item['role'], encoding='utf-8')
        self.manifest()
        spec = importlib.util.spec_from_file_location('existing_lesson90_checker', CHECKER)
        checker = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(checker)
        self.checker = checker
        self.checker.ROOT = self.root
        self.checker.MANIFEST = self.root / 'handover/manifest.json'
        self.checker.OUTPUT = self.root / 'handover/file-hashes.json'

    def manifest(self):
        (self.root / 'handover/manifest.json').write_text(json.dumps({'artifacts': self.items}), encoding='utf-8')

    def check(self):
        import contextlib
        import io
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            return self.checker.main()

    def test_original_checker_and_digest_verifier(self):
        self.assertEqual(self.check(), 0)
        self.assertEqual(verify(self.root), 8)
        (self.root / 'application.txt').write_text('Modified', encoding='utf-8')
        with self.assertRaisesRegex(ValueError, 'changed or missing'):
            verify(self.root)

    def test_original_checker_rejects_missing_role_and_symlink(self):
        self.items.pop()
        self.manifest()
        self.assertEqual(self.check(), 1)
        self.items.append({'role': 'operations', 'path': 'operations.txt'})
        self.manifest()
        (self.root / 'application.txt').unlink()
        (self.root / 'application.txt').symlink_to('corpus.txt')
        self.assertEqual(self.check(), 1)

    def test_verifier_rejects_extra_file_and_manifest_mismatch(self):
        self.assertEqual(self.check(), 0)
        extra = self.root / 'unlisted.txt'
        extra.write_text('Unlisted', encoding='utf-8')
        with self.assertRaisesRegex(ValueError, 'unlisted'):
            verify(self.root)
        extra.unlink()
        self.items[0]['path'] = 'other.txt'
        self.manifest()
        with self.assertRaisesRegex(ValueError, 'mismatch'):
            verify(self.root)

    def test_verifier_rejects_traversal_and_symlink_even_with_matching_hash(self):
        self.assertEqual(self.check(), 0)
        inv_path = self.root / 'handover/file-hashes.json'
        inventory = json.loads(inv_path.read_text())
        for name in ['../application.txt', '/application.txt']:
            self.items[0]['path'] = name
            self.manifest()
            modified = dict(inventory['files'])
            modified[name] = modified.pop('application.txt')
            inv_path.write_text(json.dumps({'files': modified}), encoding='utf-8')
            with self.assertRaisesRegex(ValueError, 'unsafe'):
                verify(self.root)
        self.items[0]['path'] = 'application.txt'
        self.manifest()
        inv_path.write_text(json.dumps(inventory), encoding='utf-8')
        (self.root / 'application.txt').unlink()
        (self.root / 'application.txt').symlink_to('corpus.txt')
        inventory['files']['application.txt'] = hashlib.sha256((self.root / 'corpus.txt').read_bytes()).hexdigest()
        inv_path.write_text(json.dumps(inventory), encoding='utf-8')
        with self.assertRaisesRegex(ValueError, 'symlink'):
            verify(self.root)
