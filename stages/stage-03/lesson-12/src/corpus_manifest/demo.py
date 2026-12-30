"""Print the verified manifest, the included documents, or a verification result."""

import argparse
from pathlib import Path

from corpus_manifest.manifest import build_manifest, verify_manifest, write_manifest

OUT = Path("out/manifest.json")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--view", choices=["all", "included", "held", "verify"], default="all")
    args = parser.parse_args()
    manifest = build_manifest(Path("corpus"))
    if args.view == "verify":
        write_manifest(manifest, OUT)
        problems = verify_manifest(manifest, Path("corpus"))
        print(f"manifest: {OUT}")
        print(f"manifest_sha256: {manifest['manifest_sha256']}")
        if problems:
            for problem in problems:
                print(f"VERIFY FAIL: {problem}")
        else:
            print("VERIFY OK: every file hash matches the manifest")
        return
    print(f"documents: {manifest['document_count']}")
    print(f"included: {manifest['included_count']}")
    print(f"held back: {manifest['held_back_count']}")
    rows = manifest["documents"]
    if args.view == "included":
        rows = [d for d in rows if d["eligible"]]
    elif args.view == "held":
        rows = [d for d in rows if not d["eligible"]]
    for d in rows:
        state = "INCLUDED" if d["eligible"] else "HELD BACK"
        reason = "; ".join(d["reasons"]) if d["reasons"] else "current employee document"
        print(
            f"{state} {d['doc_id']} | version={d['version'] or '(missing)'} | "
            f"status={d['status'] or '(missing)'} | access={d['access'] or '(missing)'} | "
            f"sha256={d['sha256'][:12]} | {reason}"
        )
    print(f"manifest_sha256: {manifest['manifest_sha256']}")


if __name__ == "__main__":
    main()
