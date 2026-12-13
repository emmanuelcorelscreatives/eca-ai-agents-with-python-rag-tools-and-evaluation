AI Agents with Python: RAG, Tools and Evaluation — Lesson 53: Prevent Replay and Duplicate Submission
Resource: replay_demo.py
Purpose: Runnable standard-library demonstration of single-use approval, a durable outbox, a lost reply, and idempotent retry against a separate local mock sandbox. Run with python replay_demo.py in a fresh working directory.

import hashlib
import json
import sqlite3
import uuid

APP_DB = 'approval_demo.db'
SANDBOX_DB = 'sandbox_demo.db'
APPROVAL_ID = 'approval-101'
REVIEWER = 'reviewer-a'  # Supplied by trusted authentication in an application.


def connect(path):
    con = sqlite3.connect(path, timeout=5, isolation_level=None)
    con.row_factory = sqlite3.Row
    return con


def fingerprint(version, payload, destination):
    bound = json.dumps([version, payload, destination], separators=(',', ':'))
    return hashlib.sha256(bound.encode('utf-8')).hexdigest()


def setup():
    con = connect(APP_DB)
    try:
        con.executescript('''
            CREATE TABLE IF NOT EXISTS drafts (
                draft_id TEXT PRIMARY KEY,
                version INTEGER NOT NULL,
                payload TEXT NOT NULL,
                destination TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS approvals (
                approval_id TEXT PRIMARY KEY,
                draft_id TEXT NOT NULL,
                version INTEGER NOT NULL,
                digest TEXT NOT NULL,
                destination TEXT NOT NULL,
                reviewer TEXT NOT NULL,
                status TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS outbox (
                key TEXT PRIMARY KEY,
                approval_id TEXT NOT NULL UNIQUE,
                payload TEXT NOT NULL,
                digest TEXT NOT NULL,
                destination TEXT NOT NULL,
                status TEXT NOT NULL
            );
        ''')
        payload = json.dumps(
            {'summary': 'Synthetic access question', 'description': 'Review request'},
            sort_keys=True,
        )
        con.execute(
            'INSERT OR IGNORE INTO drafts VALUES (?, ?, ?, ?)',
            ('draft-101', 2, payload, 'sandbox'),
        )
        con.execute(
            'INSERT OR IGNORE INTO approvals VALUES (?, ?, ?, ?, ?, ?, ?)',
            (APPROVAL_ID, 'draft-101', 2,
             fingerprint(2, payload, 'sandbox'), 'sandbox', REVIEWER, 'approved'),
        )
    finally:
        con.close()

    con = connect(SANDBOX_DB)
    try:
        con.execute('''CREATE TABLE IF NOT EXISTS tickets (
            key TEXT PRIMARY KEY,
            receipt TEXT NOT NULL,
            payload TEXT NOT NULL,
            destination TEXT NOT NULL
        )''')
    finally:
        con.close()


def approval_and_draft(con):
    return con.execute('''
        SELECT a.status, a.reviewer, a.version AS approved_version,
               a.digest AS approved_digest,
               a.destination AS approved_destination,
               d.version, d.payload, d.destination
        FROM approvals AS a
        JOIN drafts AS d ON d.draft_id = a.draft_id
        WHERE a.approval_id = ?
    ''', (APPROVAL_ID,)).fetchone()


def binding_matches(row):
    return (
        row['version'] == row['approved_version']
        and row['destination'] == row['approved_destination'] == 'sandbox'
        and fingerprint(row['version'], row['payload'], row['destination'])
            == row['approved_digest']
    )


def consume(actor):
    con = connect(APP_DB)
    try:
        con.execute('BEGIN IMMEDIATE')
        row = approval_and_draft(con)
        if row is None or row['reviewer'] != actor:
            con.rollback()
            return None, False
        if row['status'] == 'consumed':
            existing = con.execute(
                'SELECT key FROM outbox WHERE approval_id = ?', (APPROVAL_ID,)
            ).fetchone()
            if existing is None:
                raise RuntimeError('Consumed approval has no outbox action')
            con.commit()
            return existing['key'], False
        if row['status'] != 'approved' or not binding_matches(row):
            con.rollback()
            return None, False

        changed = con.execute('''
            UPDATE approvals SET status = 'consumed'
            WHERE approval_id = ? AND status = 'approved'
        ''', (APPROVAL_ID,))
        if changed.rowcount != 1:
            con.rollback()
            return None, False
        key = uuid.uuid4().hex
        con.execute('''
            INSERT INTO outbox (key, approval_id, payload, digest, destination, status)
            VALUES (?, ?, ?, ?, ?, 'pending')
        ''', (key, APPROVAL_ID, row['payload'], row['approved_digest'],
              row['destination']))
        con.commit()
        return key, True
    except Exception:
        if con.in_transaction:
            con.rollback()
        raise
    finally:
        con.close()


def sandbox_accept(key, payload, destination):
    con = connect(SANDBOX_DB)
    try:
        con.execute('BEGIN IMMEDIATE')
        con.execute('''
            INSERT INTO tickets (key, receipt, payload, destination)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(key) DO NOTHING
        ''', (key, 'sandbox-' + key, payload, destination))
        saved = con.execute(
            'SELECT receipt, payload, destination FROM tickets WHERE key = ?',
            (key,),
        ).fetchone()
        if saved['payload'] != payload or saved['destination'] != destination:
            raise ValueError('Key reused with different request data')
        con.commit()
        return saved['receipt']
    except Exception:
        if con.in_transaction:
            con.rollback()
        raise
    finally:
        con.close()


def send_pending(actor, key, lose_reply=False):
    con = connect(APP_DB)
    try:
        row = approval_and_draft(con)
        action = con.execute(
            'SELECT * FROM outbox WHERE key = ? AND approval_id = ?',
            (key, APPROVAL_ID),
        ).fetchone()
        if (row is None or action is None or row['reviewer'] != actor
                or row['status'] != 'consumed' or not binding_matches(row)
                or action['payload'] != row['payload']
                or action['digest'] != row['approved_digest']
                or action['destination'] != row['destination']):
            return None
        if action['status'] != 'pending':
            return None
        receipt = sandbox_accept(key, action['payload'], action['destination'])
        if lose_reply:
            return None  # Mock: sandbox accepted; application lost the reply.
        con.execute(
            "UPDATE outbox SET status = 'sent' WHERE key = ? AND status = 'pending'",
            (key,),
        )
        return receipt
    finally:
        con.close()


if __name__ == '__main__':
    setup()
    key, first_created = consume(REVIEWER)
    same_key, repeat_created = consume(REVIEWER)
    if key is None:
        raise RuntimeError('No approved sandbox action available')
    lost_response = send_pending(REVIEWER, key, lose_reply=True)
    retry_receipt = send_pending(REVIEWER, key)
    con = connect(SANDBOX_DB)
    try:
        ticket_count = con.execute('SELECT COUNT(*) FROM tickets').fetchone()[0]
    finally:
        con.close()
    print('first click created action:', first_created)
    print('repeat click created action:', repeat_created)
    print('repeat used stored key:', same_key == key)
    print('first send reply received:', lost_response is not None)
    print('retry returned receipt:', retry_receipt is not None)
    print('sandbox ticket count:', ticket_count)


Verified course plan date: 2026-10-23