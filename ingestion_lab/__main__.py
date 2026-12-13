import argparse
import json
from pathlib import Path

from .pipeline import build
from .samples import write_corpus


def main():
    parser = argparse.ArgumentParser(description='Inspect versioned synthetic source extraction; no indexing.')
    parser.add_argument('--output', type=Path, required=True, help='new private directory; parent must exist')
    parser.add_argument('--pdf', action='store_true', help='require the optional pypdf profile')
    args = parser.parse_args()
    if args.pdf:
        try:
            import pypdf  # Check availability before creating output.
        except ImportError:
            parser.exit(2, 'PDF profile requires a local pypdf installation; no files created.\n')
    root = args.output
    root.mkdir(mode=0o700, exist_ok=False)
    for version in (1, 2):
        version_dir = root / f'v{version}'
        write_corpus(version_dir, version)
        report = build(version_dir, enable_pdf=args.pdf)
        (root / f'v{version}-report.json').write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
        counts = ' '.join(f'{k}={v}' for k, v in sorted(report['counts'].items()))
        print(f'v{version}: {counts}')
    print('Reports contain synthetic restricted passages; keep the output directory private.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
