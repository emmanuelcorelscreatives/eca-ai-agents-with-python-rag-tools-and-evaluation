"""Build a new private offline handover directory with lesson 90's actual checker."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from .heldout import DEFAULT_SEED, evaluate as heldout
from .helpdesk import DraftStore
from .verify_package import verify


ROOT = Path(__file__).resolve().parents[1]
CHECKER = Path('modules/15/lessons/90-project-1-present-and-hand-over-the-assistant/practice/handover/check_package.py')
LESSON48 = Path('modules/08/lessons/48-milestone-6-test-the-controlled-tool-loop/practice/controlled_loop.py')


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + '\n', encoding='utf-8')


def build(output, seed=DEFAULT_SEED):
    # Reject invalid seeds before creating output; never overwrite a prior package.
    report = heldout(seed)
    output = Path(output).resolve()
    if output == ROOT or ROOT in output.parents:
        raise ValueError('output must be outside the source repository')
    output.mkdir(parents=False, exist_ok=False)
    try:
        for source in sorted((ROOT / 'offline_lab').rglob('*')):
            if source.is_symlink():
                raise ValueError('source symlinks are not allowed')
            if source.is_file() and '__pycache__' not in source.parts:
                destination = output / source.relative_to(ROOT)
                destination.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(source, destination)
        for path in [CHECKER, LESSON48]:
            destination = output / path
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / path, destination)
        handover = output / 'handover'
        handover.mkdir()
        (handover / 'dependencies.txt').write_text('Python >=3.10; standard library only. No pip dependencies.\n', encoding='utf-8')
        write_json(handover / 'corpus.json', report['corpus'])
        write_json(handover / 'evaluation.json', report)
        write_json(handover / 'build.json', {
            'profile': 'offline-handover-v1', 'seed': seed,
            'checker_path': CHECKER.as_posix(),
            'checker_sha256': hashlib.sha256((ROOT / CHECKER).read_bytes()).hexdigest(),
            'scope': 'Local synthetic evidence only; no production readiness claim.'})
        with tempfile.TemporaryDirectory(dir=output, prefix='sandbox-') as tmp:
            store = DraftStore(Path(tmp) / 'approval.sqlite')
            try:
                store.save('exercise', 'employee', 'Synthetic enrollment help')
                try:
                    store.submit('exercise', 'employee')
                except PermissionError:
                    denied = True
                else:
                    denied = False
                before = store.db.execute('SELECT count(*) FROM outbox').fetchone()[0]
                store.approve('exercise', 'employee', 1)
                store.submit('exercise', 'employee')
                store.submit('exercise', 'employee')
                after = store.db.execute('SELECT count(*) FROM outbox').fetchone()[0]
                assert denied and before == 0 and after == 1
                write_json(handover / 'approval.json', {'denied_without_approval': denied,
                           'rows_before_approval': before, 'rows_after_submit_and_replay': after,
                           'destination': 'local SQLite sandbox only'})
            finally:
                store.close()
        env = dict(os.environ, PYTHONDONTWRITEBYTECODE='1')
        test = subprocess.run([sys.executable, '-m', 'unittest', 'discover', '-s',
                               'offline_lab/tests', '-v'], cwd=output, env=env,
                              stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=60)
        (handover / 'test-results.txt').write_bytes(test.stdout)
        if test.returncode != 0:
            raise ValueError('packaged offline tests failed; inspect test-results.txt')
        roles = {
            'application': 'offline_lab/helpdesk.py',
            'dependencies': 'handover/dependencies.txt',
            'ingestion': 'offline_lab/heldout.py',
            'corpus': 'handover/corpus.json', 'tests': 'handover/test-results.txt',
            'evaluation': 'handover/evaluation.json', 'approval': 'handover/approval.json',
            'operations': 'offline_lab/HANDOVER.md'}
        artifacts = [{'role': role, 'path': path} for role, path in roles.items()]
        for path in sorted(output.rglob('*')):
            name = path.relative_to(output).as_posix()
            if path.is_file() and name not in roles.values():
                artifacts.append({'role': 'support-' + str(len(artifacts)), 'path': name})
        write_json(handover / 'manifest.json', {'artifacts': artifacts})
        check = subprocess.run([sys.executable, str(output / CHECKER)], cwd=output,
                               env=env, capture_output=True, text=True, timeout=30)
        if check.returncode:
            raise ValueError(check.stderr or check.stdout)
        return verify(output)
    except Exception:
        # Retain failure evidence; caller must use a fresh path for any retry.
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--seed', type=int, default=DEFAULT_SEED)
    args = parser.parse_args()
    count = build(args.output, args.seed)
    print(f'Built new private package; verified {count} file digests. No publication performed.')


if __name__ == '__main__':
    main()
