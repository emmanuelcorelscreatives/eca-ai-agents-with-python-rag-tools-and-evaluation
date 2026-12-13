AI Agents with Python: RAG, Tools and Evaluation — Lesson 29: Update and Delete Indexed Content
Resource: lifecycle_demo.py
Purpose: Runnable, synthetic Chroma example for replacing changed chunks and removing retired or newly ineligible documents.

import hashlib
from tempfile import TemporaryDirectory

import chromadb


def sync_doc(collection, doc_id, version, scope, chunks, retired=False):
    """Sync one trusted manifest entry into a staff-only collection."""
    old = collection.get(where={"doc_id": doc_id}, include=["metadatas"])
    old_by_id = dict(zip(old["ids"], old["metadatas"]))
    old_ids = sorted(old_by_id)

    if retired or scope != "staff":
        if old_ids:
            collection.delete(ids=old_ids)
        return

    desired_ids = {f"{doc_id}:{i}" for i in range(len(chunks))}
    stale_ids = sorted(set(old_ids) - desired_ids)
    if stale_ids:
        collection.delete(ids=stale_ids)

    for i, (text, vector) in enumerate(chunks):
        chunk_id = f"{doc_id}:{i}"
        text_hash = hashlib.sha256(text.encode("utf-8")).hexdigest()
        previous = old_by_id.get(chunk_id) or {}
        if (previous.get("version") == version
                and previous.get("scope") == scope
                and previous.get("text_hash") == text_hash):
            continue
        collection.upsert(
            ids=[chunk_id],
            embeddings=[vector],
            documents=[text],
            metadatas=[{
                "doc_id": doc_id,
                "version": version,
                "scope": scope,
                "text_hash": text_hash,
            }],
        )


def show(collection, phase):
    records = collection.get(include=["documents", "metadatas"])
    rows = sorted(zip(records["ids"], records["documents"],
                      records["metadatas"]))
    print(f"{phase}: {len(rows)} indexed chunks")
    for chunk_id, text, metadata in rows:
        print(chunk_id, "version", metadata["version"],
              "scope", metadata["scope"], "text", text)


with TemporaryDirectory() as data_dir:
    client = chromadb.PersistentClient(path=data_dir)
    collection = client.get_or_create_collection(
        name="staff_helpdesk", embedding_function=None
    )

    vpn_v1 = [
        ("VPN setup: open Settings.", [1.0, 0.0]),
        ("VPN support: email helpdesk.", [0.8, 0.2]),
        ("VPN fallback: use legacy portal.", [0.7, 0.3]),
    ]
    printer = [("Printer setup: request a driver.", [0.0, 1.0])]
    payroll = [("Payroll contact: ask the payroll team.", [0.2, 0.8])]
    sync_doc(collection, "vpn-guide", 1, "staff", vpn_v1)
    sync_doc(collection, "printer-guide", 1, "staff", printer)
    sync_doc(collection, "payroll-guide", 1, "staff", payroll)
    show(collection, "Seeded")

    sync_doc(collection, "payroll-guide", 2, "restricted", payroll)
    sync_doc(collection, "printer-guide", 1, "staff", [], retired=True)
    vpn_v2 = [
        ("VPN setup: open Settings.", [1.0, 0.0]),
        ("VPN support: use the help portal.", [0.9, 0.1]),
    ]
    sync_doc(collection, "vpn-guide", 2, "staff", vpn_v2)
    show(collection, "After changes")

    before = collection.count()
    sync_doc(collection, "vpn-guide", 2, "staff", vpn_v2)
    after = collection.count()
    records = collection.get(include=["documents", "metadatas"])
    assert before == after == 2
    assert set(records["ids"]) == {"vpn-guide:0", "vpn-guide:1"}
    assert all(m["version"] == 2 for m in records["metadatas"])
    assert "VPN support: use the help portal." in records["documents"]
    assert "VPN support: email helpdesk." not in records["documents"]
    assert "VPN fallback: use legacy portal." not in records["documents"]
    print("Repeat sync: checks passed")


Verified course plan date: 2026-10-23