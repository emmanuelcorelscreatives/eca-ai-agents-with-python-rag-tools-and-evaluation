AI Agents with Python: RAG, Tools and Evaluation — Lesson 89: Demonstrate Monitoring and Failure Handling
Resource: operations_replay.py
Purpose: Runnable standard-library fixture for inspecting sanitized events, a budget stop, a real local subprocess timeout, saved draft versions, and restart eligibility. Python documents the timeout and file-replacement operations; OWASP recommends excluding sensitive request content from routine retrieval traces. ([docs.python.org](https://docs.python.org/3/library/subprocess.html?highlight=universal_newlines&utm_source=openai))

from pathlib import Path
import hashlib
import json
import os
import subprocess
import sys
import time

STATE = Path('pilot_state.json')
SAFE_FIELDS = {
    'request_id', 'scope', 'draft_id', 'draft_version', 'status',
    'eligible', 'action', 'reason', 'used', 'limit', 'elapsed_ms'
}


def emit(stage, outcome, **fields):
    if set(fields) - SAFE_FIELDS:
        raise ValueError('Unsafe event field')
    print(json.dumps({'stage': stage, 'outcome': outcome, **fields},
                     sort_keys=True))


def fingerprint(payload):
    canonical = json.dumps(payload, sort_keys=True,
                           separators=(',', ':')).encode('utf-8')
    return hashlib.sha256(canonical).hexdigest()


def save(draft):
    temporary = STATE.with_suffix('.tmp')
    temporary.write_text(json.dumps(draft, indent=2), encoding='utf-8')
    os.replace(temporary, STATE)


def load():
    return json.loads(STATE.read_text(encoding='utf-8'))


def eligible(draft):
    decision = draft['approval']
    return bool(
        draft['status'] == 'approved'
        and decision
        and decision['version'] == draft['version']
        and decision['fingerprint'] == fingerprint(draft['payload'])
    )


def show(stage, draft):
    can_proceed = eligible(draft)
    emit(stage, draft['status'], draft_id=draft['id'],
         draft_version=draft['version'], eligible=can_proceed,
         action='preview_only' if can_proceed else 'review_required')


def main(command):
    if command == 'reset':
        draft = {
            'id': 'draft-001', 'version': 1, 'status': 'pending_review',
            'payload': {'summary': 'VPN access request',
                        'destination': 'sandbox-preview'},
            'approval': None
        }
        save(draft)
        emit('fixture', 'reset', draft_version=1,
             status='pending_review')
        return

    draft = load()  # Run reset first. Each invocation loads saved state.

    if command == 'trace':
        _fake_secret = 'FAKE-SECRET-DO-NOT-LOG'
        # Emit only named metadata; never pass request or secret content.
        emit('retrieval', 'fixture_only', request_id='demo-001',
             scope='sandbox')
        emit('model', 'fixture_only', request_id='demo-001')
        emit('draft', draft['status'], request_id='demo-001',
             draft_id=draft['id'], draft_version=draft['version'])
    elif command == 'budget':
        used, limit = 2, 2
        if used >= limit:  # No third dependency call is made.
            emit('model', 'blocked', request_id='demo-001',
                 reason='call_budget', used=used, limit=limit)
    elif command == 'timeout':
        started = time.perf_counter()
        try:
            subprocess.run(
                [sys.executable, '-c', 'import time; time.sleep(1)'],
                timeout=0.02, check=True
            )
        except subprocess.TimeoutExpired:
            elapsed = round((time.perf_counter() - started) * 1000)
            emit('dependency', 'timed_out', request_id='demo-001',
                 reason='deadline', elapsed_ms=elapsed,
                 action='no_retry')
        else:
            emit('dependency', 'completed', request_id='demo-001')
    elif command == 'approve':
        # Fixture decision only; this command does not authenticate a reviewer.
        draft['approval'] = {
            'version': draft['version'],
            'fingerprint': fingerprint(draft['payload'])
        }
        draft['status'] = 'approved'
        save(draft)
        emit('review', 'fixture_review_recorded',
             draft_version=draft['version'], eligible=eligible(draft))
    elif command == 'edit':
        draft['payload']['summary'] = 'VPN request with device details'
        draft['version'] += 1
        draft['approval'] = None
        draft['status'] = 'pending_review'
        save(draft)
        emit('draft', 'edited', draft_version=draft['version'],
             status=draft['status'], eligible=eligible(draft))
    elif command == 'status':
        show('draft', draft)
    elif command == 'restart':
        # This command runs in a fresh process and reloads STATE above.
        emit('startup', 'loaded', draft_version=draft['version'])
        show('resume', draft)
    else:
        raise SystemExit('Use: reset | trace | budget | timeout | approve | edit | status | restart')


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('Use: python operations_replay.py COMMAND')
    main(sys.argv[1])


Verified course plan date: 2026-10-23