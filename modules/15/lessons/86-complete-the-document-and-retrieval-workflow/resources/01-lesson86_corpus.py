AI Agents with Python: RAG, Tools and Evaluation — Lesson 86: Complete the Document and Retrieval Workflow
Resource: lesson86_corpus.py
Purpose: Runnable local synthetic-corpus exercise for initial indexing, a changed snapshot, and identity-scoped retrieval checks.

import hashlib
import sys

import chromadb

DB_PATH = '.chroma_l86'
COLLECTION = 'lesson86_synthetic'
PROFILE = 'lesson86_chromadb_default'
QUESTION = 'How do I reset my password?'
SCOPES = {
    'people_user': ['shared', 'people'],
    'support_user': ['shared', 'support'],
}


def passage(source, version, audience, section, text):
    chunk_id = f'{source}:v{version}:s1'
    return {
        'id': chunk_id,
        'text': text,
        'metadata': {
            'source_id': source,
            'version': version,
            'audience': audience,
            'owner': 'synthetic-help-desk',
            'location': f'synthetic/{source.lower()}.md#{section}',
            'section': section,
            'sha256': hashlib.sha256(text.encode('utf-8')).hexdigest(),
        },
    }


def rows(snapshot):
    shared = passage(
        'WELCOME', 1, 'shared', 'contact',
        'For password help, contact the help desk if the self-service steps fail.'
    )
    support = passage(
        'SUPPORT', 1, 'support', 'reset',
        'Support staff use the restricted admin reset console; do not email reset codes.'
    )
    if snapshot == 'v1':
        people = passage(
            'PW', 1, 'people', 'reset',
            'Reset your password in the self-service portal. If locked out, contact the help desk.'
        )
        legacy = passage(
            'LEGACY', 1, 'shared', 'portal',
            'The legacy portal can be used for password reset.'
        )
        return [shared, people, support, legacy]
    if snapshot == 'v2':
        people = passage(
            'PW', 2, 'people', 'reset',
            'Reset your password in the self-service portal. If locked out, contact the help desk and verify your identity.'
        )
        return [shared, people, support]
    raise ValueError('Unknown snapshot')


def collection():
    client = chromadb.PersistentClient(path=DB_PATH)
    col = client.get_or_create_collection(
        name=COLLECTION, metadata={'embedding_profile': PROFILE}
    )
    if not col.metadata or col.metadata.get('embedding_profile') != PROFILE:
        raise RuntimeError('Collection embedding profile mismatch')
    return col


def sync(snapshot):
    col = collection()
    expected = rows(snapshot)
    ids = [row['id'] for row in expected]
    col.upsert(
        ids=ids,
        documents=[row['text'] for row in expected],
        metadatas=[row['metadata'] for row in expected],
    )
    obsolete = sorted(set(col.get(include=[])['ids']) - set(ids))
    if obsolete:
        col.delete(ids=obsolete)
    print('snapshot:', snapshot)
    print('stored count:', col.count())
    print('stored IDs:', sorted(col.get(include=[])['ids']))


def search(col, identity):
    scopes = SCOPES.get(identity)
    if scopes is None:
        raise PermissionError('Unknown test identity')
    result = col.query(
        query_texts=[QUESTION],
        n_results=3,
        where={'audience': {'$in': scopes}},
        include=['metadatas', 'documents'],
    )
    ids = result['ids'][0]
    metadatas = result['metadatas'][0]
    for chunk_id, metadata in zip(ids, metadatas):
        assert metadata is not None
        assert metadata['audience'] in scopes
        print(identity, chunk_id, metadata['location'])
    return set(ids)


def verify():
    col = collection()
    expected = {row['id']: row for row in rows('v2')}
    stored = col.get(include=['documents', 'metadatas'])
    assert col.count() == len(expected) == 3
    assert set(stored['ids']) == set(expected)
    assert 'PW:v1:s1' not in stored['ids']
    assert 'LEGACY:v1:s1' not in stored['ids']
    for chunk_id, text, metadata in zip(
        stored['ids'], stored['documents'], stored['metadatas']
    ):
        assert text == expected[chunk_id]['text']
        assert metadata == expected[chunk_id]['metadata']
    people = search(col, 'people_user')
    support = search(col, 'support_user')
    assert 'PW:v2:s1' in people and 'SUPPORT:v1:s1' not in people
    assert 'SUPPORT:v1:s1' in support and 'PW:v2:s1' not in support
    try:
        search(col, 'unknown_user')
    except PermissionError:
        print('unknown_user: denied before query')
    else:
        raise AssertionError('Unknown identity was not denied')
    print('verification passed')


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('Use: python lesson86_corpus.py seed-v1|sync-v2|verify')
    if sys.argv[1] == 'seed-v1':
        sync('v1')
    elif sys.argv[1] == 'sync-v2':
        sync('v2')
    elif sys.argv[1] == 'verify':
        verify()
    else:
        raise SystemExit('Use: python lesson86_corpus.py seed-v1|sync-v2|verify')


Verified course plan date: 2026-10-23