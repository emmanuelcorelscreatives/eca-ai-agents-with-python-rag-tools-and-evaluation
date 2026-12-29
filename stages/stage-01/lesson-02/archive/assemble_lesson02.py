#!/usr/bin/env python3
"""Assemble native 4K AI Agents 2027 Lesson 2 master with the LOCKED eca_render_engine.assemble_timeline_4k().
Runs check_pre_assembly_beats() before assembly and verify_timeline_checkpoints() after.
Split beat clips are cached in scenes/asm_cache and reused while newer than their source clip."""
import json, re, shutil, subprocess, sys
from pathlib import Path

sys.path.insert(0, "/workspace/eca-bot-hub/shared/scripts")
from eca_render_engine import pick_transition, assemble_timeline_4k, verify_timeline_checkpoints
from eca_video_qa_gate import check_pre_assembly_beats

BASE = Path("/workspace/ai-agents-2027/lesson02")
AUDIO = BASE / "audio"
SCENES = BASE / "scenes"
PREPPED = SCENES / "prepped"
CACHE = SCENES / "asm_cache"
CACHE.mkdir(parents=True, exist_ok=True)

def dur(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)], text=True).strip())

plan = json.loads((BASE / "narration_plan.json").read_text())
ids = [sc["id"] for sc in plan["scenes"]]
scene_durs = {sid: dur(AUDIO / f"{sid}.wav") for sid in ids}
scene_starts, acc = {}, 0.0
for sid in ids:
    scene_starts[sid] = acc
    acc += scene_durs[sid]
audio_total = dur(AUDIO / "lesson02_master.wav")
wm = json.loads((AUDIO / "lesson02_whisper.json").read_text())
words = [w for seg in wm.get("segments", []) for w in seg.get("words", [])]

def cue(t, n=3):
    i = min(range(len(words)), key=lambda k: abs(words[k]["start"] - t))
    phrase = " ".join(re.sub(r"[^a-z0-9'\s]", "", words[j]["word"].lower()).strip() for j in range(i, min(i + n, len(words))))
    return re.sub(r"\s+", " ", phrase).strip(), round(float(words[i]["start"]), 3)

beats = []
for idx, sid in enumerate(ids[:-1]):
    raw_st = round(scene_starts[sid], 3)
    raw_en = round(scene_starts[sid] + scene_durs[sid], 3)
    phrase, ct = cue(raw_st)
    st = ct if idx > 0 and abs(ct - raw_st) <= 0.6 else raw_st
    beats.append({"id": sid, "clip_path": str(PREPPED / f"{sid}_prep.mp4"), "start": st, "end": raw_en,
                  "transition": pick_transition(idx), "cue_phrase": phrase, "cue_time": ct})
outro_raw = round(scene_starts[ids[-1]], 3)
phrase, ct = cue(outro_raw)
beats.append({"id": "s22_outro", "clip_path": str(PREPPED / "outro_4k.mp4"),
              "start": ct if abs(ct - outro_raw) <= 0.6 else outro_raw, "end": round(audio_total, 3),
              "transition": "fadeblack", "cue_phrase": phrase, "cue_time": ct})
for i in range(1, len(beats)):
    beats[i - 1]["end"] = beats[i]["start"]
beats[0]["start"] = 0.0
beats[-1]["end"] = round(audio_total, 3)

print("=== BEAT-TO-TRANSCRIPT AUDIT ===", flush=True)
for b in beats:
    delta = abs(b["start"] - b["cue_time"])
    need = b["end"] - b["start"]
    have = dur(b["clip_path"])
    print(f"  {b['id']:10s} [{b['start']:8.3f} -> {b['end']:8.3f}] dur={need:6.2f}s clip={have:6.2f}s | cue='{b['cue_phrase']}' @ {b['cue_time']} (delta={delta:.3f}s)", flush=True)
    assert delta <= 0.15, f"Beat {b['id']} drift {delta:.3f}s > 0.15s"
    assert have >= need - 0.05, f"Beat {b['id']} clip {have:.2f}s shorter than beat {need:.2f}s"

pre_errs, pre_warns, pre_metrics = check_pre_assembly_beats(
    [b["clip_path"] for b in beats], [round(b["end"] - b["start"], 3) for b in beats],
    max_beat_s=140.0, max_avg_beat_s=100.0, max_pixel_hold_s=140.0, min_adjacent_mad=0.05)
print("PRE-ASSEMBLY CHECK:", json.dumps({"errors": pre_errs, "warnings": pre_warns, "metrics": pre_metrics}), flush=True)
assert not pre_errs, pre_errs

manifest = BASE / "beats_manifest.json"
manifest.write_text(json.dumps({"beats": beats, "audio_duration": round(audio_total, 3)}, indent=2) + "\n")
out = BASE / "lesson02_4k.mp4"
report = assemble_timeline_4k(beats=beats, audio_path=str(AUDIO / "lesson02_master.wav"), out_mp4=str(out),
                              xfade_dur=0.45, chunk_size=16, max_upload_mb=470, work_dir=str(SCENES / "asm_work"),
                              keep_work=False, transition_sfx=True, hard_cut_stream_copy=True)
print("ASSEMBLE REPORT:", json.dumps(report, indent=2), flush=True)
if (BASE / "lesson02_4k.timeline.json").exists():
    shutil.copy2(BASE / "lesson02_4k.timeline.json", BASE / "timeline.json")
vr = verify_timeline_checkpoints(video_path=str(out), manifest_path=str(manifest), whisper_path=str(AUDIO / "lesson02_whisper.json"))
print("VERIFY REPORT:", json.dumps(vr, indent=2), flush=True)
assert not vr.get("errors"), vr["errors"]
print("4K MASTER ASSEMBLED & VERIFIED:", out, flush=True)
