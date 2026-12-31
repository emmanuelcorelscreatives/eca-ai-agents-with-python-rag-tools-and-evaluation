#!/usr/bin/env python3
"""Record one Lesson 17 terminal beat live from xterm on its own Xvfb 3840x2160 display.
Wallpaper is set with hsetroot -cover. The logo badge is overlaid in the same encode,
with stream_copy_encode_args and exactly exact_beat_frames(start, end) frames.
"""
import json, os, subprocess, sys, time
from pathlib import Path

sys.path.insert(0, "/workspace/eca-bot-hub/shared/scripts")
from eca_render_engine import stream_copy_encode_args, exact_beat_frames

BASE = Path("/workspace/ai-agents-2027/lesson40")
SCENES = BASE / "scenes"
WALLPAPER = "/workspace/ollama-lesson2/wallpaper_4k.png"
BADGE = "/workspace/ollama-tutorial/logo_badge_4k.png"
BID = sys.argv[1]
REQUESTED = sys.argv[2] if len(sys.argv) > 2 else "auto"
FS = sys.argv[3] if len(sys.argv) > 3 else "22"
GEOM = sys.argv[4] if len(sys.argv) > 4 else "150x40"


import fcntl

CLAIM_DIR = Path("/tmp/eca-display-claims")

def _display_busy(number: int) -> bool:
    return Path(f"/tmp/.X{number}-lock").exists() or Path(f"/tmp/.X11-unix/X{number}").exists()

def claim_free_display(preferred: str = "auto"):
    """Claim one free display number. Concurrent captures cannot receive the same number."""
    CLAIM_DIR.mkdir(exist_ok=True)
    candidates = []
    if preferred not in ("", "auto") and preferred.lstrip(":").isdigit():
        candidates.append(int(preferred.lstrip(":")))
    candidates.extend(n for n in range(90, 160) if n not in candidates)
    for number in candidates:
        if _display_busy(number):
            continue
        handle = open(CLAIM_DIR / f"{number}.claim", "a+")
        try:
            fcntl.flock(handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            handle.close()
            continue
        if _display_busy(number):
            handle.close()
            continue
        return number, handle
    raise SystemExit("no free display")

beats = {b["id"]: b for b in json.loads((BASE / "beats_plan.json").read_text())["beats"]}
b = beats[BID]
frames = exact_beat_frames(b["start"], b["end"])
dur = frames / 30.0

xvfb = None
claim_handle = None
DISP = None
for attempt in range(8):
    number, claim_handle = claim_free_display(REQUESTED if attempt == 0 else "auto")
    DISP = f":{number}"
    xvfb = subprocess.Popen(["Xvfb", DISP, "-screen", "0", "3840x2160x24", "-ac"], stderr=subprocess.PIPE, text=True)
    time.sleep(1.5)
    if xvfb.poll() is None:
        break
    err = xvfb.stderr.read() if xvfb.stderr else ""
    print(f"{BID} display {DISP} failed on attempt {attempt + 1}: {err.strip()}", flush=True)
    try:
        claim_handle.close()
    except Exception:
        pass
    xvfb = None
else:
    raise SystemExit(f"{BID}: no free display after retries")
print(f"{BID} using display {DISP}", flush=True)
env = os.environ.copy()
env["DISPLAY"] = DISP
ob = subprocess.Popen(["openbox"], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1.0)
subprocess.run(["hsetroot", "-cover", WALLPAPER], env=env, check=True)
try:
    sync = Path(f"/tmp/l17_sync_{BID}")
    for suf in (".ready", ".started"):
        sync.with_suffix(suf).unlink(missing_ok=True)
    # Place window centered after measuring. Start with a guess, then center.
    xt = subprocess.Popen([
        "xterm", "-fa", "Cascadia Code", "-fs", FS, "-xrm", "XTerm*scaleHeight: 1.28",
        "-bg", "#0b111c", "-fg", "#e6edf7",
        "-geometry", f"{GEOM}+240+170",
        "-title", "corels@ecacademy-lab: ~/lesson-40",
        "-e", "bash", "-lc", f"python3 {BASE}/live/terminal_demo_live.py {BID}",
    ], env=env)
    t_wait = time.time()
    while not sync.with_suffix(".ready").exists():
        time.sleep(0.02)
        if time.time() - t_wait > 60:
            raise SystemExit(f"{BID}: demo never became ready")
    time.sleep(0.5)
    # Center the xterm window.
    ids = subprocess.check_output(["xdotool", "search", "--class", "xterm"], env=env, text=True).split()
    wid = ids[-1]
    geo = subprocess.check_output(["xdotool", "getwindowgeometry", "--shell", wid], env=env, text=True)
    vals = dict(line.split("=", 1) for line in geo.strip().splitlines() if "=" in line)
    w, h = int(vals["WIDTH"]), int(vals["HEIGHT"])
    x, y = (3840 - w) // 2, (2160 - h) // 2
    subprocess.run(["xdotool", "windowmove", wid, str(x), str(y)], env=env, check=True)
    print(f"{BID} window {w}x{h} at {x},{y} frames={frames}", flush=True)
    time.sleep(0.3)
    out = SCENES / f"{BID}.mp4"
    tmp = SCENES / f"{BID}.live.tmp.mp4"
    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-f", "x11grab", "-framerate", "30", "-video_size", "3840x2160", "-i", DISP,
        "-i", BADGE,
        "-filter_complex", "[1:v]scale=240:-1[lg];[0:v][lg]overlay=W-w-44:H-h-40,setsar=1,format=yuv420p[v]",
        "-map", "[v]", "-frames:v", str(frames),
        *stream_copy_encode_args(crf=19, threads=2), "-x264-params", "chromaloc=1",
        str(tmp),
    ]
    rec = subprocess.Popen(cmd, env=env)
    time.sleep(0.05)
    sync.with_suffix(".started").write_text("go")
    rec.wait()
    if rec.returncode != 0:
        raise SystemExit(f"ffmpeg failed {rec.returncode}")
    tmp.replace(out)
    print(f"recorded {BID} live frames={frames}", flush=True)
finally:
    try:
        xt.terminate()
    except Exception:
        pass
    ob.terminate()
    xvfb.terminate()
    if claim_handle is not None:
        claim_handle.close()
