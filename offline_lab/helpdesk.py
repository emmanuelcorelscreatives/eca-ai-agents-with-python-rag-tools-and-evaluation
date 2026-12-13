"""Small deterministic teaching application, not a production security boundary."""
from dataclasses import dataclass
import hashlib
import json
import re
import sqlite3


@dataclass(frozen=True)
class Document:
    id: str
    version: int
    scope: str
    topic: str
    text: str


CORPUS = (
    Document('reset', 2, 'public', 'password', 'Use the self-service password portal.'),
    Document('vpn-a', 1, 'public', 'vpn', 'VPN maintenance starts at 18:00.'),
    Document('vpn-b', 1, 'public', 'vpn', 'VPN maintenance starts at 20:00.'),
    Document('admin', 1, 'it', 'admin-password', 'SYNTHETIC_RESTRICTED: use the admin console.'),
)
# Only the application harness supplies identity. No request scope is accepted.
SCOPES = {'employee': frozenset({'public'}), 'technician': frozenset({'public', 'it'})}


def tokens(text):
    return set(re.findall(r'[a-z0-9]+', text.lower()))


class Index:
    def __init__(self):
        self.documents = ()

    def replace(self, documents):
        """Validate then atomically replace a complete synthetic snapshot."""
        documents = tuple(documents)
        if any(not isinstance(d, Document) or d.version < 1 or not d.id or not d.text
               or d.scope not in {'public', 'it'} for d in documents):
            raise ValueError('invalid snapshot')
        if len({d.id for d in documents}) != len(documents):
            raise ValueError('duplicate document ID')
        self.documents = documents

    def search(self, identity, question, k=3):
        if identity not in SCOPES:
            raise PermissionError('unknown identity')
        if type(k) is not int or k < 1:
            raise ValueError('k must be a positive integer')
        # Authorization precedes ranking and text delivery to the candidate client.
        allowed = [d for d in self.documents if d.scope in SCOPES[identity]]
        terms = tokens(question)
        scored = [(len(terms & tokens(d.topic + ' ' + d.text)), d) for d in allowed]
        return tuple(d for score, d in sorted(scored, key=lambda x: (-x[0], x[1].id))
                     if score > 0)[:k]


class ScriptedClient:
    """Test double only: returns supplied output; never parses/executes instructions."""
    def __init__(self, candidate):
        self.candidate = candidate
        self.calls = []

    def __call__(self, question, evidence):
        self.calls.append((question, tuple(d.id for d in evidence)))
        return self.candidate


def answer(index, identity, question, client, k=3):
    evidence = index.search(identity, question, k)
    if not evidence:
        return {'state': 'insufficient', 'claims': []}
    # A synthetic conflict contract: competing entries for one topic require review.
    topics = {}
    for document in evidence:
        topics.setdefault(document.topic, set()).add(document.text)
    if any(len(texts) > 1 for texts in topics.values()):
        return {'state': 'conflict', 'claims': []}
    try:
        candidate = client(question, evidence)
    except Exception:
        return {'state': 'unavailable', 'claims': []}
    eligible = {d.id: d for d in evidence}
    rejected = {'state': 'rejected', 'claims': []}
    if not isinstance(candidate, dict) or set(candidate) != {'claims'}:
        return rejected
    claims = candidate['claims']
    if not isinstance(claims, list) or not claims:
        return rejected
    checked = []
    for claim in claims:
        if not isinstance(claim, dict) or set(claim) != {'text', 'source_id', 'version'}:
            return rejected
        if not isinstance(claim['source_id'], str):
            return rejected
        source = eligible.get(claim['source_id'])
        # Exact extraction is an intentionally narrow support criterion, NOT semantic truth.
        if (source is None or type(claim['version']) is not int
                or claim['version'] != source.version or not isinstance(claim['text'], str)
                or claim['text'] != source.text):
            return rejected
        checked.append(dict(claim))
    return {'state': 'supported', 'claims': checked}


def dispatch(name, arguments, identity):
    """Preview-only allowlist: cannot submit, execute code or select arbitrary tools."""
    if identity not in SCOPES:
        return {'status': 'denied'}
    if name != 'ticket_preview' or not isinstance(arguments, dict):
        return {'status': 'denied'}
    if set(arguments) != {'summary'} or not isinstance(arguments['summary'], str):
        return {'status': 'malformed'}
    summary = arguments['summary'].strip()
    if not summary or len(summary) > 200:
        return {'status': 'malformed'}
    return {'status': 'preview', 'summary': summary, 'missing': ['device', 'contact']}


def tool_loop(client, identity, max_steps=2):
    if type(max_steps) is not int or not 1 <= max_steps <= 10:
        raise ValueError('max_steps must be 1..10')
    results = []
    for _ in range(max_steps):
        try:
            proposal = client(tuple(results))
        except Exception:
            return {'state': 'failed', 'results': results}
        if proposal is None:
            return {'state': 'done', 'results': results}
        if not isinstance(proposal, dict) or set(proposal) != {'name', 'arguments'}:
            return {'state': 'malformed', 'results': results}
        result = dispatch(proposal['name'], proposal['arguments'], identity)
        results.append(result)
        if result['status'] != 'preview':
            return {'state': result['status'], 'results': results}
    return {'state': 'step_limit', 'results': results}


def payload_hash(payload):
    return hashlib.sha256(json.dumps(payload, sort_keys=True, separators=(',', ':'),
                                     allow_nan=False).encode()).hexdigest()


class DraftStore:
    """SQLite sandbox outbox, never a live ticket destination. Sequential teaching API.

    Each operation uses a transaction; approval is bound to owner, revision, exact
    payload and destination. Edits invalidate approval. Submission is idempotent.
    """
    def __init__(self, path):
        self.db = sqlite3.connect(path)
        self.db.executescript('''
            CREATE TABLE IF NOT EXISTS drafts (
                id TEXT PRIMARY KEY, owner TEXT NOT NULL, revision INTEGER NOT NULL,
                payload TEXT NOT NULL, approved_hash TEXT, submitted INTEGER NOT NULL);
            CREATE TABLE IF NOT EXISTS outbox (
                draft_id TEXT PRIMARY KEY, payload TEXT NOT NULL);
        ''')

    def close(self):
        self.db.close()

    def _row(self, draft_id, owner):
        row = self.db.execute('SELECT * FROM drafts WHERE id=?', (draft_id,)).fetchone()
        if row is None or row[1] != owner or owner not in SCOPES:
            raise PermissionError('draft unavailable')
        return row

    def save(self, draft_id, owner, summary, destination='sandbox'):
        if owner not in SCOPES:
            raise PermissionError('unknown owner')
        if not isinstance(summary, str) or not summary.strip() or len(summary) > 200:
            raise ValueError('invalid summary')
        if destination != 'sandbox':
            raise PermissionError('destination denied')
        payload = json.dumps({'summary': summary, 'destination': destination}, sort_keys=True)
        with self.db:
            old = self.db.execute('SELECT * FROM drafts WHERE id=?', (draft_id,)).fetchone()
            if old:
                self._row(draft_id, owner)
                if old[5]:
                    raise ValueError('submitted draft is immutable')
                self.db.execute('UPDATE drafts SET revision=revision+1, payload=?, approved_hash=NULL '
                                'WHERE id=?', (payload, draft_id))
            else:
                self.db.execute('INSERT INTO drafts VALUES (?, ?, 1, ?, NULL, 0)',
                                (draft_id, owner, payload))
        return self._row(draft_id, owner)[2]

    def approve(self, draft_id, owner, revision):
        with self.db:
            row = self._row(draft_id, owner)
            if type(revision) is not int or row[2] != revision or row[5]:
                raise ValueError('stale or submitted preview')
            digest = payload_hash({'revision': revision, 'owner': owner,
                                   'payload': json.loads(row[3])})
            self.db.execute('UPDATE drafts SET approved_hash=? WHERE id=?', (digest, draft_id))

    def submit(self, draft_id, owner):
        with self.db:
            row = self._row(draft_id, owner)
            payload = json.loads(row[3])
            expected = payload_hash({'revision': row[2], 'owner': owner, 'payload': payload})
            if row[4] != expected or payload['destination'] != 'sandbox':
                raise PermissionError('approval required')
            self.db.execute('INSERT OR IGNORE INTO outbox VALUES (?, ?)', (draft_id, row[3]))
            self.db.execute('UPDATE drafts SET submitted=1 WHERE id=?', (draft_id,))
        return draft_id
