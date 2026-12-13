AI Agents with Python: RAG, Tools and Evaluation — Lesson 77: Cache Without Crossing Access Boundaries
Resource: cache_demo.py
Purpose: Runnable, standard-library-only example and assertions for cache isolation, permission revocation, and source updates.

DOCS = {
    'staff': ('Use the service desk form.', 'staff'),
    'security': ('Security-approved access only.', 'security'),
}
ACL = {
    'alex': {'staff', 'security'},
    'blair': {'staff'},
}
CACHE = {}
CORPUS_VERSION = 1


def ask(user, doc_id):
    # In an application, user and scopes must come from trusted server state.
    if user not in ACL or doc_id not in DOCS:
        raise PermissionError('Denied')
    text, required_scope = DOCS[doc_id]
    scopes = ACL[user]
    if required_scope not in scopes:
        raise PermissionError('Denied')

    key = (user, tuple(sorted(scopes)), CORPUS_VERSION, doc_id)
    if key not in CACHE:
        CACHE[key] = text
    return CACHE[key]


def revoke(user, scope):
    ACL[user].remove(scope)
    for key in list(CACHE):
        if key[0] == user:
            del CACHE[key]


def replace(doc_id, new_text):
    global CORPUS_VERSION
    _, required_scope = DOCS[doc_id]
    DOCS[doc_id] = (new_text, required_scope)
    CORPUS_VERSION += 1
    CACHE.clear()


def expect_denied(user, doc_id):
    try:
        ask(user, doc_id)
    except PermissionError:
        return
    raise AssertionError(f'Unexpected access: {user}, {doc_id}')


if __name__ == '__main__':
    assert ask('alex', 'security') == 'Security-approved access only.'
    assert ask('blair', 'staff') == 'Use the service desk form.'
    expect_denied('blair', 'security')
    assert not any(key[0] == 'blair' and key[3] == 'security'
                   for key in CACHE)

    revoke('alex', 'security')
    assert not any(key[0] == 'alex' for key in CACHE)
    expect_denied('alex', 'security')

    replace('staff', 'Use the updated service desk form.')
    assert ask('blair', 'staff') == 'Use the updated service desk form.'
    assert all(key[2] == CORPUS_VERSION for key in CACHE)
    print('Isolation, permission change, and source update checks passed.')

Verified course plan date: 2026-10-23