#!/usr/bin/env python3
"""Record the live 4K browser provenance scene (s06): official uv installation docs, then the Ollama download page."""
import json, os, subprocess, time
from pathlib import Path

BASE = Path("/workspace/ai-agents-2027/lesson02")
SCENES = BASE / "scenes"
WALLPAPER = "/workspace/ollama-lesson2/wallpaper_4k.png"
PROFILE = "/tmp/l02_chrome_profile"
tim = {s["id"]: s["duration"] for s in json.loads((BASE / "audio/scene_timings.json").read_text())["scenes"]}
DUR = tim["s06"] + 2.5
UV = "https://docs.astral.sh/uv/getting-started/installation/"
OLLAMA = "https://ollama.com/download"

disp = ":95"
xvfb = subprocess.Popen(["Xvfb", disp, "-screen", "0", "3840x2160x24", "-ac"])
time.sleep(1.5)
env = os.environ.copy(); env["DISPLAY"] = disp
ob = subprocess.Popen(["openbox"], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1.0)
subprocess.run(["hsetroot", "-cover", WALLPAPER], env=env, check=False)
chrome = subprocess.Popen([
    "google-chrome", "--no-sandbox", "--disable-gpu", "--no-first-run", "--no-default-browser-check",
    f"--user-data-dir={PROFILE}", "--window-size=1680,910", "--window-position=120,85",
    "--force-device-scale-factor=2", UV,
], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(9)
try:
    out = SCENES / "s06.mp4"
    rec = subprocess.Popen([
        "ffmpeg", "-y", "-v", "error", "-f", "x11grab", "-framerate", "30", "-video_size", "3840x2160", "-i", disp,
        "-t", f"{DUR:.2f}", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
        "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", str(out),
    ], env=env)
    t0 = time.time()
    switched = False
    while rec.poll() is None:
        el = time.time() - t0
        if not switched and el >= 24.6:
            subprocess.run(["xdotool", "key", "ctrl+l"], env=env)
            time.sleep(0.4)
            subprocess.run(["xdotool", "type", "--delay", "45", OLLAMA], env=env)
            time.sleep(0.4)
            subprocess.run(["xdotool", "key", "Return"], env=env)
            switched = True
        time.sleep(0.1)
    print("recorded", out, out.stat().st_size / 1e6, "MB")
finally:
    chrome.terminate(); ob.terminate(); xvfb.terminate()
