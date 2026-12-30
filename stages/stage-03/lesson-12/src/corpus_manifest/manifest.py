"""Build a reproducible manifest with hashes, versions, and access metadata."""

import hashlib
import json
from pathlib import Path

CORPUS = Path("corpus")
REQUIRED = ("doc_id", "title", "version", "effective_date", "status", "access")


def parse_header(text: str) -> tuple[dict, str]:
    if not text.startswith("---"):
        return {}, text
    parts = text.split("---", 2)
    if len(parts) < 3:
        return {}, text
    header = {}
    for line in parts[1].splitlines():
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        header[key.strip()] = value.strip()
    return header, parts[2].strip()


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def classify(header: dict) -> tuple[bool, list[str]]:
    reasons = []
    missing = [field for field in REQUIRED if not header.get(field)]
    if missing:
        reasons.append("missing " + ", ".join(missing))
    status = header.get("status") or "missing"
    access = header.get("access") or "missing"
    if status == "superseded":
        reasons.append("superseded by " + (header.get("superseded_by") or "unknown"))
    if status == "conflicting":
        reasons.append("conflicts with a current policy")
    if access == "hr":
        reasons.append("restricted to hr")
    eligible = not reasons and status == "current" and access == "employee"
    return eligible, reasons


def build_manifest(folder: Path = CORPUS) -> dict:
    documents = []
    for path in sorted(folder.iterdir()):
        if path.suffix != ".md":
            continue
        raw = path.read_text(encoding="utf-8")
        header, body = parse_header(raw)
        eligible, reasons = classify(header)
        documents.append({
            "file": path.name,
            "doc_id": header.get("doc_id", ""),
            "title": header.get("title", ""),
            "version": header.get("version", ""),
            "effective_date": header.get("effective_date", ""),
            "status": header.get("status", ""),
            "access": header.get("access", ""),
            "sha256": sha256_text(raw),
            "body_sha256": sha256_text(body),
            "eligible": eligible,
            "reasons": reasons,
        })
    included = [d for d in documents if d["eligible"]]
    held = [d for d in documents if not d["eligible"]]
    manifest = {
        "pipeline": "corpus-manifest",
        "pipeline_version": "0.12.0",
        "document_count": len(documents),
        "included_count": len(included),
        "held_back_count": len(held),
        "documents": documents,
    }
    canonical = json.dumps(manifest, sort_keys=True, separators=(",", ":"))
    manifest["manifest_sha256"] = sha256_text(canonical)
    return manifest


def write_manifest(manifest: dict, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def verify_manifest(manifest: dict, folder: Path = CORPUS) -> list[str]:
    problems = []
    stored = manifest.get("manifest_sha256", "")
    body = {k: v for k, v in manifest.items() if k != "manifest_sha256"}
    canonical = json.dumps(body, sort_keys=True, separators=(",", ":"))
    if sha256_text(canonical) != stored:
        problems.append("manifest hash does not match its contents")
    by_file = {d["file"]: d for d in manifest.get("documents", [])}
    for path in sorted(folder.iterdir()):
        if path.suffix != ".md":
            continue
        entry = by_file.get(path.name)
        if entry is None:
            problems.append(f"{path.name} is missing from the manifest")
            continue
        current = sha256_text(path.read_text(encoding="utf-8"))
        if current != entry["sha256"]:
            problems.append(f"{path.name} hash changed")
    return problems
