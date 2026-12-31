#!/usr/bin/env python3
"""Pre-assembly sparse check. Uses eca_video_qa_gate.check_empty_frames so sampling
(fps=1/3, scale=640:360, JPEG q:v 4) and thresholds match the 4K QA gate.
Also scores each clip's opening frame with the same body crop and thresholds,
because the gate skips the first sampled frame of a clip.
"""
import json, subprocess, sys, tempfile
from pathlib import Path
import numpy as np
from PIL import Image

sys.path.insert(0, "/workspace/eca-bot-hub/shared/scripts")
from eca_video_qa_gate import check_empty_frames

BASE = Path("/workspace/ai-agents-2027/lesson44")
SCENES = BASE / "scenes"
plan = json.loads((BASE / "beats_plan.json").read_text())["beats"]

def score_image(path):
    arr = np.asarray(Image.open(path).convert("RGB"), dtype=np.float32)
    h, w, _ = arr.shape
    body = arr[int(h * 0.26):int(h * 0.84), int(w * 0.08):int(w * 0.92), :]
    std_val = float(body.std())
    gx = np.abs(np.diff(body, axis=1)).mean()
    gy = np.abs(np.diff(body, axis=0)).mean()
    edge_energy = float(gx + gy)
    med = np.median(body, axis=(0, 1))
    diff = np.linalg.norm(body - med, axis=2)
    fg_ratio = float((diff > 28.0).mean())
    lum = body.max(axis=2)
    bright = lum > (float(np.median(lum)) + 45.0)
    bright_frac = float(bright.mean())
    bright_rows = float(bright.any(axis=1).mean())
    dark_backdrop = float(np.median(lum)) < 70.0
    pure_fadeblack = float(np.mean(lum)) < 4.0
    sparse_title_only = (not pure_fadeblack) and dark_backdrop and bright_frac < 0.004 and bright_rows < 0.15
    body_mean_lum = body.mean(axis=2)
    light_backdrop = float(np.median(body_mean_lum)) > 195.0
    dark_ink_frac = float((body_mean_lum < 205.0).mean())
    sharp_edge_frac = float(
        ((np.abs(np.diff(body_mean_lum, axis=1)) > 12.0).mean()
         + (np.abs(np.diff(body_mean_lum, axis=0)) > 12.0).mean()) / 2.0
    )
    blank_light_scroll = light_backdrop and dark_ink_frac < 0.012 and sharp_edge_frac < 0.003 and edge_energy < 1.8
    mid_y = body_mean_lum.shape[0] // 2
    def _half_is_blank(h_arr):
        h_ink = float((h_arr < 205.0).mean())
        h_edg = float(((np.abs(np.diff(h_arr, axis=1)) > 12.0).mean() + (np.abs(np.diff(h_arr, axis=0)) > 12.0).mean()) / 2.0)
        return h_ink < 0.004 and h_edg < 0.0015 and float(h_arr.std()) < 8.0
    half_blank_light_scroll = (
        light_backdrop and (not blank_light_scroll) and dark_ink_frac < 0.055 and sharp_edge_frac < 0.012
        and (_half_is_blank(body_mean_lum[:mid_y, :]) or _half_is_blank(body_mean_lum[mid_y:, :]))
    )
    sparse = (
        ((not pure_fadeblack) and dark_backdrop and edge_energy < 2.2 and fg_ratio < 0.025 and std_val < 18.0)
        or sparse_title_only or blank_light_scroll or half_blank_light_scroll
    )
    return sparse, {"std": round(std_val, 2), "edge_energy": round(edge_energy, 2), "fg_ratio": round(fg_ratio, 4),
                    "bright_frac": round(bright_frac, 4), "bright_rows": round(bright_rows, 3)}

def opening_check(clip):
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "open.jpg"
        subprocess.check_call([
            "ffmpeg", "-v", "error", "-i", str(clip), "-frames:v", "1",
            "-vf", "scale=640:360", "-q:v", "4", str(out),
        ])
        return score_image(out)

report = []
failed = []
for b in plan:
    clip = SCENES / f"{b['id']}.mp4"
    if not clip.exists():
        failed.append({"id": b["id"], "reason": "missing clip"})
        continue
    fails, total = check_empty_frames(str(clip), sample_sec=3, is_short=False)
    open_sparse, open_metrics = opening_check(clip)
    row = {"id": b["id"], "kind": b["kind"], "gate_samples": total, "gate_failures": fails,
           "opening_sparse": open_sparse, "opening": open_metrics}
    report.append(row)
    flag = "FAIL" if fails or open_sparse else "ok"
    print(f"{flag:4s} {b['id']:5s} {b['kind']:8s} samples={total} gate_fails={len(fails)} opening_sparse={open_sparse} opening={open_metrics}", flush=True)
    if fails or open_sparse:
        failed.append(row)

out = BASE / "qa"
out.mkdir(exist_ok=True)
(out / "pre_assembly_sparse.json").write_text(json.dumps({"report": report, "failed": failed}, indent=2))
if failed:
    raise SystemExit(f"PRE-ASSEMBLY SPARSE CHECK FAILED: {[f.get('id') for f in failed]}")
print("PRE-ASSEMBLY SPARSE CHECK PASSED", len(report))
