AI Agents with Python: RAG, Tools and Evaluation — Lesson 51: Persist Draft and Approval State
Resource: draft_state.py
Purpose: Runnable synthetic SQLite example for creating, reading, editing, and recording draft decisions. SQLite behavior follows the official Python and SQLite documentation. ([docs.python.org](https://docs.python.org/3/library/sqlite3.html?utm_source=openai))

import argparse
import sqlite3
from contextlib import closing
from pathlib import Path

DB = Path(__file__).with_name("drafts.sqlite3")


def connect():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init(conn):
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS drafts (
            id TEXT PRIMARY KEY,
            version INTEGER NOT NULL CHECK (version >= 1),
            requester_id TEXT NOT NULL,
            status TEXT NOT NULL CHECK (
                status IN ('pending_review', 'approved', 'rejected')
            ),
            destination TEXT NOT NULL,
            title TEXT NOT NULL,
            body TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS decisions (
            id INTEGER PRIMARY KEY,
            draft_id TEXT NOT NULL REFERENCES drafts(id),
            version INTEGER NOT NULL CHECK (version >= 1),
            reviewer_id TEXT NOT NULL,
            decision TEXT NOT NULL CHECK (decision IN ('approve', 'reject')),
            note TEXT NOT NULL,
            decided_at TEXT NOT NULL DEFAULT (
                strftime('%Y-%m-%dT%H:%M:%fZ', 'now')
            ),
            UNIQUE(draft_id, version)
        );
    """)
    print("Tables ready")


def seed(conn):
    with conn:
        conn.execute(
            """INSERT INTO drafts
               (id, version, requester_id, status, destination, title, body)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (
                "D-100", 1, "user-17", "pending_review", "Help-desk queue",
                "VPN access after device change",
                "Please update VPN access after a device change.",
            ),
        )
    print("Draft D-100 saved")


def show(conn, draft_id):
    row = conn.execute(
        """SELECT id, version, requester_id, status, destination, title, body
           FROM drafts WHERE id = ?""",
        (draft_id,),
    ).fetchone()
    if row is None:
        raise ValueError("Draft not found")

    print(
        f"Draft: {row['id']} | version: {row['version']} | "
        f"requester: {row['requester_id']} | status: {row['status']}"
    )
    print(f"Destination: {row['destination']}")
    print(f"Title: {row['title']}")
    print(f"Body: {row['body']}")

    history = conn.execute(
        """SELECT version, reviewer_id, decision, note, decided_at
           FROM decisions WHERE draft_id = ? ORDER BY id""",
        (draft_id,),
    ).fetchall()
    print("Decision history:")
    if not history:
        print("  (none)")
    for item in history:
        print(
            f"  version {item['version']}: {item['decision']} "
            f"by {item['reviewer_id']} at {item['decided_at']} "
            f"({item['note']})"
        )


def decide(conn, draft_id, expected_version, reviewer_id, decision):
    status = {"approve": "approved", "reject": "rejected"}[decision]
    with conn:
        changed = conn.execute(
            """UPDATE drafts SET status = ?
               WHERE id = ? AND version = ? AND status = 'pending_review'""",
            (status, draft_id, expected_version),
        )
        if changed.rowcount != 1:
            raise ValueError("Draft missing, version changed, or not pending review")
        conn.execute(
            """INSERT INTO decisions
               (draft_id, version, reviewer_id, decision, note)
               VALUES (?, ?, ?, ?, ?)""",
            (draft_id, expected_version, reviewer_id, decision, "Demo decision"),
        )
    print("Decision recorded")


def edit(conn, draft_id, expected_version):
    new_body = (
        "Please update VPN access after a device change; "
        "callback time not provided."
    )
    with conn:
        changed = conn.execute(
            """UPDATE drafts
               SET body = ?, version = version + 1, status = 'pending_review'
               WHERE id = ? AND version = ?""",
            (new_body, draft_id, expected_version),
        )
        if changed.rowcount != 1:
            raise ValueError("Draft missing or version changed")
    print("New version saved")


def main():
    parser = argparse.ArgumentParser()
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("init")
    commands.add_parser("seed")
    show_cmd = commands.add_parser("show")
    show_cmd.add_argument("draft_id")
    decide_cmd = commands.add_parser("decide")
    decide_cmd.add_argument("draft_id")
    decide_cmd.add_argument("version", type=int)
    decide_cmd.add_argument("reviewer_id")
    decide_cmd.add_argument("decision", choices=("approve", "reject"))
    edit_cmd = commands.add_parser("edit")
    edit_cmd.add_argument("draft_id")
    edit_cmd.add_argument("version", type=int)
    args = parser.parse_args()

    try:
        with closing(connect()) as conn:
            if args.command == "init":
                init(conn)
            elif args.command == "seed":
                seed(conn)
            elif args.command == "show":
                show(conn, args.draft_id)
            elif args.command == "decide":
                decide(conn, args.draft_id, args.version,
                       args.reviewer_id, args.decision)
            elif args.command == "edit":
                edit(conn, args.draft_id, args.version)
    except (ValueError, sqlite3.IntegrityError) as exc:
        parser.exit(2, f"State error: {exc}\n")


if __name__ == "__main__":
    main()


Verified course plan date: 2026-10-23