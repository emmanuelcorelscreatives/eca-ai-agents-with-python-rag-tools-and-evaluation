"""Verify a local digest inventory, not authorship, safety or test correctness."""
import argparse
import hashlib
import json
from pathlib import Path


def verify(root):
    root = Path(root)
    if root.is_symlink() or any(p.is_symlink() for p in root.rglob('*')):
        raise ValueError('symlink package entry')
    for name in ['handover/manifest.json', 'handover/file-hashes.json']:
        p = root / name
        if p.is_symlink() or p.parent.is_symlink() or not p.is_file():
            raise ValueError('missing or symlink inventory')
    manifest = json.loads((root / 'handover/manifest.json').read_text(encoding='utf-8'))
    inventory = json.loads((root / 'handover/file-hashes.json').read_text(encoding='utf-8'))['files']
    entries = manifest['artifacts']
    roles = [entry['role'] for entry in entries]
    paths = [entry['path'] for entry in entries]
    if len(set(roles)) != len(roles) or len(set(paths)) != len(paths):
        raise ValueError('duplicate manifest entries')
    required = {'application', 'dependencies', 'ingestion', 'corpus', 'tests', 'evaluation', 'approval', 'operations'}
    if not required <= set(roles) or set(paths) != set(inventory):
        raise ValueError('manifest/inventory mismatch')
    for name, digest in inventory.items():
        p = Path(name)
        if p.is_absolute() or '..' in p.parts or p == Path('.'):
            raise ValueError('unsafe artifact path')
        if any(root.joinpath(*p.parts[:i]).is_symlink() for i in range(1, len(p.parts)+1)):
            raise ValueError('symlink artifact')
        full = root / p
        if not full.is_file() or hashlib.sha256(full.read_bytes()).hexdigest() != digest:
            raise ValueError(f'changed or missing artifact: {name}')
    expected = set(paths) | {'handover/manifest.json', 'handover/file-hashes.json'}
    # Generated caches may be present after replay, but never arbitrary unlisted files.
    actual = {p.relative_to(root).as_posix() for p in root.rglob('*')
              if p.is_file() and '__pycache__' not in p.parts}
    if actual != expected:
        raise ValueError('unlisted or missing package files')
    return len(paths)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('package', type=Path)
    args = parser.parse_args()
    try:
        count = verify(args.package)
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.exit(1, f'Verification failed: {error}\n')
    print(f'Verified {count} listed file digests; not an authenticity or readiness claim.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
