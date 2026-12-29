#!/usr/bin/env python3
"""Prep Lesson 2 scene clips to native 4K yuv420p tv/bt709 and add the logo badge.
Caches unchanged prepped clips: a clip is skipped when it is newer than its source scene."""
import json, subprocess, sys
from pathlib import Path

sys.path.insert(0, "/workspace/eca-bot-hub/shared/scripts")
from eca_render_engine import FPS

BASE = Path("/workspace/ai-agents-2027/lesson02")
AUDIO = BASE / "audio"
SCENES = BASE / "scenes"
PREPPED = SCENES / "prepped"
PREPPED.mkdir(parents=True, exist_ok=True)
BADGE = "/workspace/ollama-tutorial/logo_badge_4k.png"
OUTRO = "/workspace/ollama-tutorial/outro_4k.png"
FORCE = "--force" in sys.argv

def dur(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)], text=True).strip())

plan = json.loads((BASE / "narration_plan.json").read_text())
scene_durs = {sc["id"]: dur(AUDIO / f"{sc['id']}.wav") for sc in plan["scenes"]}

def src_for(sid):
    if sid == "s21":
        return SCENES / "s21_montage.mp4"
    raw = SCENES / f"{sid}_raw.mp4"
    return raw if raw.exists() else SCENES / f"{sid}.mp4"

def fresh(out, src):
    return out.exists() and not FORCE and out.stat().st_mtime >= src.stat().st_mtime and dur(out) > 1

XFD = 0.45
for sc in plan["scenes"]:
    sid = sc["id"]
    if sid == "s22":
        continue
    src = src_for(sid)
    out = PREPPED / f"{sid}_prep.mp4"
    target = scene_durs[sid] + XFD + 0.6
    if fresh(out, src) and abs(dur(out) - target) < 0.2:
        print(f"cached {sid}: {dur(out):.2f}s", flush=True)
        continue
    sd = dur(src)
    pad = max(0.0, target - sd + 0.5)
    vf = f"[0:v]scale=3840:2160:flags=lanczos:out_range=tv,format=yuv420p,fps={FPS},setsar=1"
    if pad > 0.02:
        vf += f",tpad=stop_mode=clone:stop_duration={pad:.3f}"
    vf += f",trim=duration={target:.3f},setpts=PTS-STARTPTS[v0];[1:v]scale=240:-1[lg];[v0][lg]overlay=W-w-44:H-h-40,scale=out_range=tv,format=yuv420p[v]"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(src), "-i", BADGE, "-filter_complex", vf, "-map", "[v]", "-an",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-color_range", "tv",
                    "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                    "-bsf:v", "h264_metadata=chroma_sample_loc_type=0", "-t", f"{target:.3f}", str(out)], check=True)
    print(f"prepped {sid}: src {sd:.2f}s -> {dur(out):.2f}s (target {target:.2f}s)", flush=True)

outro = PREPPED / "outro_4k.mp4"
if not outro.exists() or FORCE:
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-loop", "1", "-t", f"{scene_durs['s22'] + 1.2:.3f}", "-i", OUTRO,
                    "-vf", f"scale=3840:2160:flags=lanczos:out_range=tv,format=yuv420p,fps={FPS},setsar=1", "-an",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-color_range", "tv",
                    "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                    "-bsf:v", "h264_metadata=chroma_sample_loc_type=0", str(outro)], check=True)
print("prep done", flush=True)
