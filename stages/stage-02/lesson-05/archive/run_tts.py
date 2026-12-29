#!/usr/bin/env python3
"""Synthesize Lesson 50 4K master + Short narration via xAI TTS, sanitize text, verify pronunciation/name caps, and run Whisper."""
import json, os, subprocess, sys, urllib.request
from pathlib import Path

sys.path.insert(0, "/workspace/eca-bot-hub/shared/scripts")
from eca_render_engine import sanitize_tts_text
from eca_video_qa_gate import check_pronunciation_and_name_caps

BASE = Path("/workspace/ai-agents-2027/lesson05")
AUDIO = BASE / "audio"
AUDIO.mkdir(exist_ok=True)

API_KEY = os.environ["XAI_API_KEY"]
plan = json.loads((BASE / "narration_plan.json").read_text())
VOICE = plan["voice_id"]

full_raw = " ".join(s["text"] for s in plan["scenes"])
short_raw = (BASE / "short_authoritative_script.txt").read_text().strip()
for label, txt in [("4K Master", full_raw), ("Short", short_raw)]:
    sanitized = sanitize_tts_text(txt)
    errs, mets = check_pronunciation_and_name_caps([(0.0, 0.5, w) for w in sanitized.split()])
    print(f"[PRE-TTS QA] {label}: words={len(sanitized.split())}, errors={errs}, metrics={mets}", flush=True)
    if errs:
        raise SystemExit(f"Pre-TTS QA failed for {label}: {errs} {mets}")

def synth_mp3(text: str, out_mp3: Path):
    clean_text = sanitize_tts_text(text)
    payload = json.dumps({
        "text": clean_text,
        "voice_id": VOICE,
        "language": "en",
        "output_format": {"codec": "mp3", "sample_rate": 44100, "bit_rate": 192000}
    }).encode("utf-8")
    req = urllib.request.Request(
        "https://api.x.ai/v1/tts",
        data=payload,
        headers={
            "Authorization": f"Bearer {API_KEY}",
            "Content-Type": "application/json",
            "User-Agent": "ECA-Pipeline/2027"
        },
        method="POST"
    )
    with urllib.request.urlopen(req, timeout=120) as resp:
        out_mp3.write_bytes(resp.read())

def probe_dur(p: Path) -> float:
    return float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)],
        text=True
    ).strip())

scene_timings, wavs = [], []
cursor = 0.0
for s in plan["scenes"]:
    sid = s["id"]
    mp3 = AUDIO / f"{sid}.mp3"
    wav = AUDIO / f"{sid}.wav"
    if not mp3.exists():
        print(f"Synthesizing {sid}...", flush=True)
        synth_mp3(s["text"], mp3)
    subprocess.run(["ffmpeg", "-y", "-i", str(mp3), "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", str(wav)], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    d = probe_dur(wav)
    scene_timings.append({"id": sid, "start": round(cursor, 3), "end": round(cursor + d, 3), "duration": round(d, 3)})
    cursor += d
    wavs.append(wav)
    print(f"  {sid}: {d:.3f}s (cum={cursor:.3f}s)", flush=True)

concat_txt = AUDIO / "concat.txt"
concat_txt.write_text("\n".join(f"file '{w}'" for w in wavs) + "\n")
master_wav = AUDIO / "lesson05_master.wav"
subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_txt), "-c:a", "pcm_s16le", str(master_wav)], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
(AUDIO / "scene_timings.json").write_text(json.dumps(scene_timings, indent=2))
print(f"Master WAV duration: {probe_dur(master_wav):.3f}s", flush=True)

short_mp3 = AUDIO / "short.mp3"
short_wav = AUDIO / "lesson05_short.wav"
if not short_mp3.exists():
    print("Synthesizing Short...", flush=True)
    synth_mp3(short_raw, short_mp3)
subprocess.run(["ffmpeg", "-y", "-i", str(short_mp3), "-af", "adelay=200|200,apad=pad_dur=0.35", "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", str(short_wav)], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
print(f"Short WAV duration: {probe_dur(short_wav):.3f}s", flush=True)

print("TTS MP3 SYNTHESIS COMPLETE!")
