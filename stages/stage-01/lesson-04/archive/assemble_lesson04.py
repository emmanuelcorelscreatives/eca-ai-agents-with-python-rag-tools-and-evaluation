#!/usr/bin/env python3
"""Assemble Lesson 4 4K master from single-pass stream-copy-compatible beat clips."""
import json, re, shutil, subprocess, sys, time
from pathlib import Path
sys.path.insert(0, "/workspace/eca-bot-hub/shared/scripts")
from eca_render_engine import pick_transition, assemble_timeline_4k, verify_timeline_checkpoints, exact_beat_frames
from eca_video_qa_gate import check_pre_assembly_beats

BASE = Path("/workspace/ai-agents-2027/lesson04")
AUDIO = BASE / "audio"
SCENES = BASE / "scenes"

def frames_of(p):
    return int(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=nb_frames", "-of", "csv=p=0", str(p)], text=True).strip().rstrip(","))

audio_total = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(AUDIO / "lesson04_master.wav")], text=True).strip())
wm = json.loads((AUDIO / "lesson04_whisper.json").read_text())
words = [w for seg in wm.get("segments", []) for w in seg.get("words", [])]
def cue(t, n=3):
    i = min(range(len(words)), key=lambda k: abs(words[k]["start"] - t))
    phrase = " ".join(re.sub(r"[^a-z0-9'\s]", "", words[j]["word"].lower()).strip() for j in range(i, min(i + n, len(words))))
    return re.sub(r"\s+", " ", phrase).strip(), round(float(words[i]["start"]), 3)

plan = json.loads((BASE / "beats_plan.json").read_text())["beats"]
beats = []
for idx, b in enumerate(plan):
    clip = SCENES / f"{b['id']}.mp4"
    phrase, ct = cue(b["start"])
    want = exact_beat_frames(b["start"], b["end"])
    have = frames_of(clip)
    print(f"  {b['id']:5s} [{b['start']:8.3f} -> {b['end']:8.3f}] want={want} have={have} cue='{phrase}' @ {ct} delta={abs(ct-b['start']):.3f}", flush=True)
    assert have >= want, (b["id"], have, want)
    beats.append({"id": b["id"], "clip_path": str(clip), "start": b["start"], "end": b["end"],
                  "transition": pick_transition(idx), "cue_phrase": phrase, "cue_time": ct})
beats[-1]["end"] = round(audio_total, 3)

pre_errs, pre_warns, pre_metrics = check_pre_assembly_beats(
    [b["clip_path"] for b in beats], [round(b["end"] - b["start"], 3) for b in beats],
    max_beat_s=140.0, max_avg_beat_s=100.0, max_pixel_hold_s=140.0, min_adjacent_mad=0.05)
print("PRE-ASSEMBLY CHECK:", json.dumps({"errors": pre_errs, "warnings": pre_warns, "metrics": pre_metrics}), flush=True)
print("NOTE: check_pre_assembly_beats is the General Videos pacing check; recorded only, course-lesson QA is eca_video_qa_gate.py", flush=True)

manifest = BASE / "beats_manifest.json"
manifest.write_text(json.dumps({"beats": beats, "audio_duration": round(audio_total, 3)}, indent=2) + "\n")
out = BASE / "lesson04_4k.mp4"
t0 = time.time()
report = assemble_timeline_4k(beats=beats, audio_path=str(AUDIO / "lesson04_master.wav"), out_mp4=str(out),
                              xfade_dur=0.45, chunk_size=16, max_upload_mb=470, work_dir=str(SCENES / "asm_work"),
                              keep_work=False, transition_sfx=True, hard_cut_stream_copy=True, act_break_indices=[1, 3, 5, 14, 21, 23])
print("ASSEMBLY SECONDS:", round(time.time() - t0, 1), flush=True)
print("ASSEMBLE REPORT:", json.dumps(report, indent=2), flush=True)
vr = verify_timeline_checkpoints(video_path=str(out), manifest_path=str(manifest), whisper_path=str(AUDIO / "lesson04_whisper.json"))
print("VERIFY REPORT:", json.dumps(vr, indent=2), flush=True)
assert not vr.get("errors"), vr["errors"]
print("4K MASTER ASSEMBLED & VERIFIED:", out, flush=True)
