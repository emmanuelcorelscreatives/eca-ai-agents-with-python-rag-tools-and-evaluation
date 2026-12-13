AI Agents with Python: RAG, Tools and Evaluation — Lesson 90: Project 1: Present and Hand Over the Assistant
Resource: handover/check_package.py
Purpose: Check required artifact references and generate digests for the listed files without claiming that their contents or test outcomes are correct.

from pathlib import Path
import hashlib
import json
import sys

ROOT = Path.cwd().resolve()
MANIFEST = ROOT / "handover" / "manifest.json"
OUTPUT = ROOT / "handover" / "file-hashes.json"
REQUIRED = {
    "application", "dependencies", "ingestion", "corpus",
    "tests", "evaluation", "approval", "operations",
}


def digest(path):
    value = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            value.update(block)
    return value.hexdigest()


def main():
    try:
        items = json.loads(MANIFEST.read_text(encoding="utf-8"))["artifacts"]
        if not isinstance(items, list):
            raise ValueError("artifacts must be a list")
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"Cannot read manifest: {error}", file=sys.stderr)
        return 1

    errors = []
    found_roles = set()
    found_paths = set()
    hashes = {}
    for item in items:
        if not isinstance(item, dict):
            errors.append("Each artifact must be an object")
            continue
        role, name = item.get("role"), item.get("path")
        if not isinstance(role, str) or not isinstance(name, str):
            errors.append("Each artifact needs string role and path")
            continue
        if role in found_roles:
            errors.append(f"Duplicate role: {role}")
        found_roles.add(role)
        if name in found_paths:
            errors.append(f"Duplicate path: {name}")
        found_paths.add(name)
        relative = Path(name)
        if (not name or "REPLACE_WITH_" in name or relative.is_absolute()
                or ".." in relative.parts or relative == Path(".")):
            errors.append(f"Invalid or unresolved path for {role}: {name}")
            continue
        path = ROOT / relative
        if any((ROOT.joinpath(*relative.parts[:i])).is_symlink()
               for i in range(1, len(relative.parts) + 1)):
            errors.append(f"Symlink is not allowed for {role}: {name}")
            continue
        if not path.is_file():
            errors.append(f"Missing file for {role}: {name}")
            continue
        hashes[name] = digest(path)

    for role in sorted(REQUIRED - found_roles):
        errors.append(f"Missing role: {role}")
    if errors:
        for error in errors:
            print(error, file=sys.stderr)
        return 1
    OUTPUT.write_text(
        json.dumps({"files": hashes}, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    print(f"Listed files checked: {len(hashes)}")
    print(f"Digests written: {OUTPUT.relative_to(ROOT)}")
    print("File checks do not establish test results or content safety.")
    return 0


if __name__ == "__main__":
    sys.exit(main())


Verified course plan date: 2026-10-23