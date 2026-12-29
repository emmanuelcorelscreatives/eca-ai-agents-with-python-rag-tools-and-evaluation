#!/usr/bin/env python3
"""Timed LIVE terminal demos for AI Agents 2027 Lesson 2.

Every command is really executed in the lesson-02 lab folder; output is never faked.
The pane is never cleared, so no frame is blank. Commands are typed character by
character, and Enter is pressed at the scheduled cue (slightly behind narration).
Times are seconds relative to the scene start.
"""
import os, subprocess, sys, time
from pathlib import Path

LAB = Path("/workspace/ai-agents-2027/repo/stages/stage-01/lesson-02")
os.chdir(LAB)
os.environ["PATH"] = "/workspace/tools/ollama/bin:" + os.environ["PATH"]
os.environ["UV_NO_PROGRESS"] = "1"
SID = sys.argv[1]
SYNC = Path(f"/tmp/l02_sync_{SID}")
PROMPT = "\x1b[1;32mcorels@ecacademy-lab\x1b[0m:\x1b[1;34m~/lesson-02\x1b[0m$ "
T0 = None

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

def type_cmd(cmd, cps=28):
    sys.stdout.write(PROMPT)
    sys.stdout.flush()
    for ch in cmd:
        sys.stdout.write(ch)
        sys.stdout.flush()
        time.sleep(1.0 / cps)

def step(cmd, at, enter_delay=0.25, show=None):
    """Type the command so it is fully typed ~0.6s before the cue, press Enter at cue+enter_delay."""
    shown = show or cmd
    typing_time = len(shown) / 28 + 0.3
    wait_until(max(0.0, at - typing_time))
    type_cmd(shown)
    wait_until(at + enter_delay)
    sys.stdout.write("\n")
    sys.stdout.flush()
    run(cmd)

def prime(cmd):
    """Show the first command and its real output before recording starts (populated t=0)."""
    sys.stdout.write(PROMPT + cmd + "\n")
    sys.stdout.flush()
    run(cmd)

SCENES = {
  "s01": {
    "prime": "nl -ba naive/naive_setup.py | sed -n '9,17p'",
    "steps": [
      ("uv run python naive/naive_setup.py", 4.0),
      ("ls -laC", 17.9),
      ("cat .python-version pyproject.toml | head -12", 23.3),
    ],
  },
  "s07": {
    "prime": "pwd && ls -aC",
    "steps": [
      ("uv --version", 2.6),
      ("python3 --version", 6.0),
      ("cat .python-version", 10.5),
      ("uv python list --only-installed", 27.0),
      ("grep -n 'requires-python' pyproject.toml", 34.3),
    ],
  },
  "s08": {
    "prime": "nl -ba naive/naive_setup.py",
    "steps": [
      ("uv run python naive/naive_setup.py", 34.6),
      ("grep -c 'timeout=' naive/naive_setup.py || echo '^ no timeout setting in naive_setup.py'", 44.0),
    ],
  },
  "s09": {
    "prime": "nl -ba pyproject.toml",
    "steps": [
      ("nl -ba pyproject.toml | sed -n '1,6p'", 5.0),
      ("nl -ba pyproject.toml | sed -n '7,11p'", 15.7),
      ("nl -ba pyproject.toml | sed -n '12,15p'", 39.9),
      ("nl -ba pyproject.toml | sed -n '16,21p'", 46.4),
      ("nl -ba pyproject.toml | sed -n '22,24p'", 57.1),
    ],
  },
  "s10": {
    "prime": "ls pyproject.toml uv.lock",
    "steps": [
      ("uv lock --check", 7.6),
      ("head -14 uv.lock", 10.7),
      ("grep -c 'sha256:' uv.lock | sed 's/^/sha256 fingerprints in uv.lock: /'", 22.6),
      ("uv sync --locked", 27.3),
      ("uv tree", 34.9),
    ],
  },
  "s11": {
    "prime": "ls -aC",
    "steps": [
      ("nl -ba .env.example", 2.3),
      ("cat .gitignore", 36.8),
    ],
  },
  "s12": {
    "prime": "ls src/helpdesk_workspace",
    "steps": [
      ("nl -ba src/helpdesk_workspace/config.py | sed -n '15,27p'", 6.9),
      ("nl -ba src/helpdesk_workspace/config.py | sed -n '30,37p'", 38.2),
    ],
  },
  "s13": {
    "prime": "nl -ba src/helpdesk_workspace/config.py | sed -n '30,37p'",
    "steps": [
      ("nl -ba src/helpdesk_workspace/config.py | sed -n '39,52p'", 0.3),
      ("nl -ba src/helpdesk_workspace/config.py | sed -n '54,61p'", 33.9),
      ("nl -ba src/helpdesk_workspace/config.py | sed -n '64,75p'", 40.6),
      ("nl -ba src/helpdesk_workspace/config.py | sed -n '78,96p'", 46.9),
      ("nl -ba src/helpdesk_workspace/config.py | sed -n '105,111p'", 59.0),
    ],
  },
  "s14": {
    "prime": "ls src/helpdesk_workspace",
    "steps": [
      ("nl -ba src/helpdesk_workspace/providers.py | sed -n '1,6p'", 2.7),
      ("nl -ba src/helpdesk_workspace/providers.py | sed -n '17,25p'", 5.2),
      ("nl -ba src/helpdesk_workspace/providers.py | sed -n '28,39p'", 17.4),
      ("nl -ba src/helpdesk_workspace/providers.py | sed -n '42,47p'", 27.2),
      ("nl -ba src/helpdesk_workspace/providers.py | sed -n '53,62p'", 42.8),
      ("nl -ba src/helpdesk_workspace/providers.py | sed -n '63,79p'", 50.6),
      ("nl -ba src/helpdesk_workspace/providers.py | sed -n '88,91p'", 68.4),
    ],
  },
  "s15": {
    "prime": "ls src/helpdesk_workspace/cli.py",
    "steps": [
      ("uv run python -m helpdesk_workspace.cli", 1.7),
    ],
  },
  "s16": {
    "prime": "uv run python -m helpdesk_workspace.cli",
    "steps": [
      ("uv run python -m helpdesk_workspace.cli --provider ollama", 12.8),
    ],
  },
  "s17": {
    "prime": "uv run python -m helpdesk_workspace.cli --show-config",
    "steps": [
      ("AGENT_PROVIDER=magic uv run python -m helpdesk_workspace.cli; echo \"exit code: $?\"", 2.4),
      ("AGENT_TIMEOUT_SECONDS=soon uv run python -m helpdesk_workspace.cli", 14.4),
      ("AGENT_PROVIDER=openai_compatible uv run python -m helpdesk_workspace.cli", 20.8),
      ("AGENT_PROVIDER=openai_compatible AGENT_API_KEY=sk-test-secret-value uv run python -m helpdesk_workspace.cli --show-config", 27.7),
      ("AGENT_PROVIDER=ollama AGENT_BASE_URL=http://127.0.0.1:11999/v1 uv run python -m helpdesk_workspace.cli", 34.9),
    ],
  },
  "s18": {
    "prime": "curl -s http://127.0.0.1:11434/ && echo ' <- Ollama server is up'",
    "steps": [
      ("ollama --version", 3.1),
      ("ollama list", 8.0),
      ("curl -s http://127.0.0.1:11434/api/tags | python -m json.tool | grep -E '\"name\"|quantization|parameter_size'", 15.0),
    ],
  },
  "s19": {
    "prime": "ls tests",
    "steps": [
      ("uv run python -m pytest -v", 2.0),
      ("nl -ba tests/conftest.py", 14.0),
      ("nl -ba tests/test_config.py | sed -n '40,50p'", 30.0),
      ("nl -ba tests/test_providers.py | sed -n '30,44p'", 45.2),
      ("uv run python -m pytest -q", 61.7),
    ],
  },
}

sc = SCENES[SID]
prime(sc["prime"])
SYNC.with_suffix(".ready").write_text("ready")
while not SYNC.with_suffix(".started").exists():
    time.sleep(0.01)
T0 = time.time()
for cmd, at in sc["steps"]:
    step(cmd, at)
while True:
    time.sleep(1)
