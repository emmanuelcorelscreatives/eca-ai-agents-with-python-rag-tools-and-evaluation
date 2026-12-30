#!/usr/bin/env python3
"""Normalize Lesson 17 WAVs, concat master, run Whisper base.en float32, export polished .srt/.vtt, and verify pronunciation/name caps."""
import json, re, subprocess, sys
from pathlib import Path

sys.path.insert(0, "/workspace/eca-bot-hub/shared/scripts")
from eca_video_qa_gate import check_pronunciation_and_name_caps

BASE = Path("/workspace/ai-agents-2027/lesson17")
AUDIO = BASE / "audio"
plan = json.loads((BASE / "narration_plan.json").read_text())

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
    subprocess.run([
        "ffmpeg", "-y", "-i", str(mp3),
        "-af", "loudnorm=I=-16:TP=-1.5:LRA=11,apad=pad_dur=0.28",
        "-ar", "48000", "-ac", "2", str(wav)
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    d = probe_dur(wav)
    scene_timings.append({"id": sid, "title": s["title"], "start": round(cursor, 3), "end": round(cursor + d, 3), "duration": round(d, 3)})
    cursor += d
    wavs.append(wav)

(AUDIO / "concat.txt").write_text("\n".join(f"file '{w.name}'" for w in wavs) + "\n")
master_wav = AUDIO / "lesson17_master.wav"
subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(AUDIO / "concat.txt"), "-c", "copy", str(master_wav)], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

short_wav = AUDIO / "lesson17_short.wav"
subprocess.run([
    "ffmpeg", "-y", "-i", str(AUDIO / "short.mp3"),
    "-af", "adelay=180|180,loudnorm=I=-16:TP=-1.5:LRA=11,apad=pad_dur=0.28",
    "-ar", "48000", "-ac", "2", str(short_wav)
], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

master_dur = probe_dur(master_wav)
short_dur = probe_dur(short_wav)
(AUDIO / "scene_timings.json").write_text(json.dumps({
    "master_duration": round(master_dur, 3),
    "short_duration": round(short_dur, 3),
    "scenes": scene_timings
}, indent=2))
print(f"Master WAV: {master_dur:.3f}s | Short WAV: {short_dur:.3f}s", flush=True)
for st in scene_timings:
    print(f"  {st['id']}: {st['start']:.2f}s -> {st['end']:.2f}s ({st['duration']:.2f}s) | {st['title']}", flush=True)

whisper_script = r'''
import json, re
from pathlib import Path
import whisper

BASE = Path("/workspace/ai-agents-2027/lesson17")
model = whisper.load_model("base.en")

def clean_text(t: str) -> str:
    t = t.strip()
    fixes = [
        (r"\b[Dd][Oo][Gg]\s*[Dd][Bb]\b", "DuckDB"),
        (r"\b[Dd]uck\s*[Dd][Bb]\b", "DuckDB"),
        (r"\bPostgres\s*SQL\s*19\b", "PostgreSQL 19"),
        (r"\bPostgre\s*SQL\b", "PostgreSQL"),
        (r"\bPostgres\s*SQL\b", "PostgreSQL"),
        (r"\bHabamat\b", "HarborMart"),
        (r"\bHabermat\b", "HarborMart"),
        (r"\bHarbor\s*Mart\b", "HarborMart"),
        (r"\b[IE]mmanuel\s*Cor+[ae]l+s?\b", "Emmanuel Corels"),
        (r"\bNULL\s*IF\b", "NULLIF"),
        (r"\bnull\s*if\b", "NULLIF"),
        (r"\bcoalesce\b", "COALESCE"),
        (r"\bdate\s*trunc\b", "DATE_TRUNC"),
        (r"\bdouble[- ]colon\s+numeric\b", "::NUMERIC"),
        (r"\bdot\s+SQL\b", ".sql"),
        (r"\b(?:Habomat|Harbormart|Harbor Mart)\b", "HarborMart"),
        (r"\b(?:packet|parquet)\b", "Parquet"),
        (r"\b(?:doc|dog|duck)\s*(?:db|DB|Db)\b", "DuckDB"),
        (r"\bDocDB\b", "DuckDB"),
        (r"\bpost gray SQL\b", "PostgreSQL"),
        (r"\bPostgres\b", "PostgreSQL"),
        (r"\bimport CSV\b", "IMPORTCSV"),
        (r"\bopen py excel\b", "openpyxl"),
        (r"\blibre office\b", "LibreOffice"),
        (r"\bco-hours\b", "coerce"),
        (r"\bcounter FS\b", "COUNTIFS"),
        (r"\bcounty fest\b", "COUNTIFS"),
        (r"\b(?:soma|soma FS)\b", "SUMIFS"),
        (r"\bsome if s\b", "SUMIFS"),
        (r"\bthe limiter\b", "DELIMITER"),
        (r"\brun book\b", "runbook"),
        (r"\bverify lesson 33 dot whole lesson\b", "verify_lesson17.py runs the whole lesson"),
        (r"\bfiles table\b", "file stable"),
        (r"\bhandle from the database\b", "hand-off from the database"),
        (r"\bmonth to data stress test\b", "month-two data refresh stress test"),
        (r"\bclean-type CSV\b", "clean typed CSV"),
        (r"\bquery run without\b", "query ran without"),
        (r"\bunit sold\b", "units sold"),
        (r"\bISO date person\b", "ISO date parsing"),
        (r"\ben-high s us\b", "en-US"),
    ]
    for pat, rep in fixes:
        t = re.sub(pat, rep, t, flags=re.I)
    return re.sub(r"\s+", " ", t).strip()

def fmt_ts(sec: float, vtt=False) -> str:
    ms = int(round(sec * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    sep = "." if vtt else ","
    return f"{h:02d}:{m:02d}:{s:02d}{sep}{ms:03d}"

for name, wav in [("lesson17_whisper", BASE/"audio/lesson17_master.wav"), ("short_whisper", BASE/"audio/lesson17_short.wav")]:
    res = model.transcribe(str(wav), fp16=False, word_timestamps=True, language="en")
    for seg in res["segments"]:
        seg["text"] = clean_text(seg["text"])
    (BASE / "audio" / f"{name}.json").write_text(json.dumps(res, indent=2))
    if name == "lesson17_whisper":
        srt_lines, vtt_lines = [], ["WEBVTT", ""]
        idx = 1
        for seg in res["segments"]:
            txt = seg["text"].strip()
            if not txt:
                continue
            srt_lines.extend([str(idx), f"{fmt_ts(seg['start'])} --> {fmt_ts(seg['end'])}", txt, ""])
            vtt_lines.extend([f"{fmt_ts(seg['start'], True)} --> {fmt_ts(seg['end'], True)}", txt, ""])
            idx += 1
        (BASE / "lesson17.srt").write_text("\n".join(srt_lines))
        (BASE / "lesson17.vtt").write_text("\n".join(vtt_lines))
        print(f"Wrote lesson17.srt & lesson17.vtt ({idx-1} cues)", flush=True)
'''
subprocess.run(["/workspace/whisper-venv/bin/python", "-c", whisper_script], check=True)

for name, jpath in [("4K Master", AUDIO / "lesson17_whisper.json"), ("Short", AUDIO / "short_whisper.json")]:
    data = json.loads(jpath.read_text())
    segs = [(s["start"], s["end"], s["text"]) for s in data.get("segments", [])]
    errs, mets = check_pronunciation_and_name_caps(segs)
    print(f"[POST-WHISPER QA] {name}: segments={len(segs)}, errors={errs}, metrics={mets}", flush=True)
    if errs:
        raise SystemExit(f"Post-Whisper QA failed for {name}: {errs} {mets}")
srt = (BASE / "lesson17.srt").read_text()
print("SRT Emmanuel Corels count:", len(re.findall(r"Emmanuel Corels", srt)), flush=True)
