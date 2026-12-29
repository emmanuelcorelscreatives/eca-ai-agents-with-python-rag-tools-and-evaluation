#!/usr/bin/env python3
"""Record native 4K live terminal scenes for Lesson 2 on Xvfb :96 with wallpaper framing."""
import json, os, subprocess, sys, time
from pathlib import Path

BASE = Path("/workspace/ai-agents-2027/lesson02")
SCENES = BASE / "scenes"
WALLPAPER = "/workspace/ollama-lesson2/wallpaper_4k.png"
tim = {s["id"]: s["duration"] for s in json.loads((BASE / "audio/scene_timings.json").read_text())["scenes"]}
only = sys.argv[1:]
IDS = [s for s in ["s01","s07","s08","s09","s10","s11","s12","s13","s14","s15","s16","s17","s18","s19"] if not only or s in only]
BG = {"s01": "#1a0f14", "s08": "#1a0f14", "s17": "#1a0f14", "s16": "#0d1a14", "s19": "#0d1a14"}

disp = ":96"
xvfb = subprocess.Popen(["Xvfb", disp, "-screen", "0", "3840x2160x24", "-ac"])
time.sleep(1.5)
env = os.environ.copy()
env["DISPLAY"] = disp
ob = subprocess.Popen(["openbox"], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1.0)
subprocess.run(["hsetroot", "-cover", WALLPAPER], env=env, check=False)
try:
    for sid in IDS:
        sync = Path(f"/tmp/l02_sync_{sid}")
        for suf in (".ready", ".started"):
            sync.with_suffix(suf).unlink(missing_ok=True)
        xt = subprocess.Popen([
            "xterm", "-fa", "Cascadia Code", "-fs", "27", "-xrm", "XTerm*scaleHeight: 1.28",
            "-bg", BG.get(sid, "#0b111c"), "-fg", "#e6edf7",
            "-geometry", "118x36+240+170",
            "-e", "bash", "-lc", f"python3 {BASE}/terminal_demo.py {sid}",
        ], env=env)
        t_wait = time.time()
        while not sync.with_suffix(".ready").exists():
            time.sleep(0.02)
            if time.time() - t_wait > 60:
                raise SystemExit(f"{sid}: demo never became ready")
        time.sleep(0.4)
        dur_s = tim[sid] + 2.5
        out = SCENES / f"{sid}.mp4"
        print(f"Recording {sid} ({dur_s:.1f}s)...", flush=True)
        rec = subprocess.Popen([
            "ffmpeg", "-y", "-v", "error",
            "-f", "x11grab", "-framerate", "30", "-video_size", "3840x2160", "-i", disp,
            "-t", f"{dur_s:.2f}",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
            "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
            str(out),
        ], env=env)
        time.sleep(0.05)
        sync.with_suffix(".started").write_text("go")
        rec.wait()
        xt.terminate()
        try: xt.wait(timeout=3)
        except Exception: xt.kill()
        print(f"  Recorded {out.name} ({out.stat().st_size / 1e6:.1f} MB)", flush=True)
finally:
    ob.terminate()
    xvfb.terminate()
