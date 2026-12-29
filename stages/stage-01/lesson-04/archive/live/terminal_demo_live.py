#!/usr/bin/env python3
"""Timed LIVE xterm demos for Lesson 4. Every command really runs in the lesson-04 lab.
The pane is never cleared. Commands are typed character by character.
Times are seconds relative to the beat start.
"""
import json, os, subprocess, sys, time
from pathlib import Path

LAB = Path("/workspace/ai-agents-2027/repo/stages/stage-01/lesson-04")
os.chdir(LAB)
os.environ["UV_NO_PROGRESS"] = "1"
BID = sys.argv[1]
SYNC = Path(f"/tmp/l03_sync_{BID}")
PROMPT = "\x1b[1;32mcorels@ecacademy-lab\x1b[0m:\x1b[1;34m~/lesson-04\x1b[0m$ "
PLAN = {b["id"]: b for b in json.loads(Path("/workspace/ai-agents-2027/lesson04/beats_plan.json").read_text())["beats"]}
GT = Path("/workspace/ai-agents-2027/lesson04/gt/cmd")
T0 = None

def cmd_text(cid):
    return (GT / f"{cid}.cmd").read_text().strip()

def now():
    return time.time() - T0

def wait_until(t):
    while now() < t:
        time.sleep(0.02)

def run(cmd):
    res = subprocess.run(cmd, shell=True, text=True, capture_output=True, cwd=LAB)
    out = (res.stdout or "") + (res.stderr or "")
    if out and not out.endswith("\n"):
        out += "\n"
    sys.stdout.write(out)
    sys.stdout.flush()

def type_cmd(cmd, cps=26):
    sys.stdout.write(PROMPT)
    sys.stdout.flush()
    for ch in cmd:
        sys.stdout.write(ch)
        sys.stdout.flush()
        time.sleep(1.0 / cps)

def step(cmd, at):
    typing_time = len(cmd) / 26 + 0.3
    wait_until(max(0.0, at - typing_time))
    type_cmd(cmd)
    wait_until(at + 0.25)
    sys.stdout.write("\n")
    sys.stdout.flush()
    run(cmd)

def prime(cmd):
    sys.stdout.write(PROMPT + cmd + "\n")
    sys.stdout.flush()
    run(cmd)

# Extra real commands shown before recording so the first frame is populated and dense.
EXTRA_PRIME = {
    "b01": ["ls -la", "nl -ba naive/trust_everything.py | sed -n '1,20p'"],
    "b03": ["ls -la", "nl -ba trust_map.json | sed -n '1,12p'"],
    "b06a": ["ls -la", "nl -ba data_classification.json | sed -n '1,12p'"],
    "b06b": ["uv run python -m helpdesk_trust.show --map"],
    "b07a": ["uv run python -m helpdesk_trust.show --map"],
    "b07b": ["uv run python -m helpdesk_trust.show --classification"],
    "b08a": ["uv run python -m helpdesk_trust.show --classification"],
    "b08b": ["nl -ba src/helpdesk_trust/classify.py"],
    "b09a": ["nl -ba src/helpdesk_trust/classify.py"],
    "b09b": ["nl -ba src/helpdesk_trust/boundaries.py | sed -n '1,28p'"],
    "b10": ["nl -ba src/helpdesk_trust/boundaries.py | sed -n '1,28p'"],
    "b11a": ["nl -ba src/helpdesk_trust/boundaries.py | sed -n '30,40p'"],
    "b11b": ["uv run python -m helpdesk_trust.show --cases cases/crossings.json"],
    "b12": ["uv run python -m helpdesk_trust.show --cases cases/crossings.json"],
    "b13a": ["uv run python -m helpdesk_trust.show --cases cases/crossings.json"],
    "b13b": ["nl -ba src/helpdesk_trust/evaluate.py | sed -n '16,47p'"],
    "b14a": ["nl -ba src/helpdesk_trust/evaluate.py | sed -n '16,47p'"],
    "b14b": ["uv run python -m pytest -v"],
}

beat = PLAN[BID]
primes = list(EXTRA_PRIME.get(BID, []))
steps = []
for ev in beat.get("events", []):
    kind = ev[0]
    if kind == "prime":
        c = cmd_text(ev[1])
        if c not in primes:
            primes.append(c)
    elif kind in ("run", "clear_show"):
        steps.append((cmd_text(ev[1]), float(ev[2])))
    elif kind == "banner":
        steps.append(("__BANNER__" + ev[2], float(ev[1])))

for c in primes:
    prime(c)

SYNC.with_suffix(".ready").write_text("ready")
while not SYNC.with_suffix(".started").exists():
    time.sleep(0.01)
T0 = time.time()
for cmd, at in steps:
    if cmd.startswith("__BANNER__"):
        wait_until(at)
        sys.stdout.write("\n\x1b[1;33m================  " + cmd[len("__BANNER__"):] + "  ================\x1b[0m\n")
        sys.stdout.write("\x1b[1;33mPause the video and write your prediction before the next run.\x1b[0m\n\n")
        sys.stdout.flush()
    else:
        step(cmd, at)
sys.stdout.write(PROMPT)
sys.stdout.flush()
while True:
    time.sleep(1)
