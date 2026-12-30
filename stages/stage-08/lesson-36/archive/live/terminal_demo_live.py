#!/usr/bin/env python3
"""Timed LIVE xterm demos for Lesson 17. Every command really runs in the lesson-36 lab.
A clear_show event clears the pane before typing the next command. Commands are typed character by character.
Times are seconds relative to the beat start.
"""
import json, os, subprocess, sys, time
from pathlib import Path

LAB = Path("/workspace/ai-agents-2027/repo/stages/stage-08/lesson-36")
os.chdir(LAB)
os.environ["UV_NO_PROGRESS"] = "1"
BID = sys.argv[1]
SYNC = Path(f"/tmp/l17_sync_{BID}")
PROMPT = "\x1b[1;32mcorels@ecacademy-lab\x1b[0m:\x1b[1;34m~/lesson-36\x1b[0m$ "
PLAN = {b["id"]: b for b in json.loads(Path("/workspace/ai-agents-2027/lesson36/beats_plan.json").read_text())["beats"]}
GT = Path("/workspace/ai-agents-2027/lesson36/gt/cmd")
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

def step(cmd, at, clear=False):
    typing_time = len(cmd) / 26 + 0.3
    wait_until(max(0.0, at - typing_time))
    if clear:
        sys.stdout.write("\x1b[2J\x1b[H")
        sys.stdout.flush()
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
    "b01a": [cmd_text("c14")],
    "b01b": [cmd_text("c14")],
    "b03a": [cmd_text("c14")],
    "b03b": [cmd_text("c14"), cmd_text("c01")],
    "b03c": [cmd_text("c04")],
    "b03d": [cmd_text("c14"), cmd_text("c06")],
    "b06a": [cmd_text("c01")],
    "b06b": [cmd_text("c01")],
    "b07a": [cmd_text("c02")],
    "b07b": [cmd_text("c02")],
    "b07c": [cmd_text("c15")],
    "b08a": [cmd_text("c14"), cmd_text("c03")],
    "b08b": [cmd_text("c05")],
    "b08c": [cmd_text("c14"), cmd_text("c07")],
    "b09a": [cmd_text("c16")],
    "b09b": [cmd_text("c10")],
    "b10": [cmd_text("c07"), cmd_text("c09")],
    "b11a": [cmd_text("c14"), cmd_text("c09")],
    "b11b": [cmd_text("c11")],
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
    elif kind == "run":
        steps.append((cmd_text(ev[1]), float(ev[2]), False))
    elif kind == "clear_show":
        steps.append((cmd_text(ev[1]), float(ev[2]), True))
    elif kind == "banner":
        steps.append(("__BANNER__" + ev[2], float(ev[1]), False))

for c in primes:
    prime(c)

SYNC.with_suffix(".ready").write_text("ready")
while not SYNC.with_suffix(".started").exists():
    time.sleep(0.01)
T0 = time.time()
for cmd, at, clear in steps:
    if cmd.startswith("__BANNER__"):
        wait_until(at)
        sys.stdout.write("\n\x1b[1;33m================  " + cmd[len("__BANNER__"):] + "  ================\x1b[0m\n")
        sys.stdout.write("\x1b[1;33mPause the video and write your prediction before the next run.\x1b[0m\n\n")
        sys.stdout.flush()
    else:
        step(cmd, at, clear)
sys.stdout.write(PROMPT)
sys.stdout.flush()
while True:
    time.sleep(1)
