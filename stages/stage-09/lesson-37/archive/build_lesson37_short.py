#!/usr/bin/env python3
"""Build the 9:16 companion Short for AI Agents 2027 Lesson 34 with authoritative script-aligned captions."""
import subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, "/workspace/eca-bot-hub/shared/scripts")
from eca_render_engine import write_authoritative_short_ass

BASE = Path("/workspace/ai-agents-2027/lesson37")
SCENES = BASE / "scenes"
AUDIO = BASE / "audio"
QA = BASE / "qa"
QA.mkdir(exist_ok=True)
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

SHORT_SCRIPT = (BASE / "short_authoritative_script.txt").read_text().strip()
SHORT_WAV = AUDIO / "lesson37_short.wav"
SHORT_DUR = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(SHORT_WAV)], text=True).strip())
print("Short audio duration:", SHORT_DUR, flush=True)
assert 20.0 <= SHORT_DUR <= 30.0, SHORT_DUR

ass_path = BASE / "short_l37.ass"
manifest = write_authoritative_short_ass(audio_path=str(SHORT_WAV), authoritative_text=SHORT_SCRIPT, ass_path=str(ass_path),
                                         margin_v=315, font_size=54, max_words_per_cue=5)
print("Short subtitle manifest written", flush=True)

# Deep teal studio gradient, distinct from Lesson 8 rust.
bg = Image.new("RGBA", (1080, 1920), (36, 24, 40, 255))
dr = ImageDraw.Draw(bg)
for y in range(1920):
    t = y / 1920.0
    dr.line([(0, y), (1080, y)], fill=(int(42 - 10 * t), int(22 - 6 * t), int(48 - 12 * t), 255))
f_brand = ImageFont.truetype(FONT, 30)
f_h1 = ImageFont.truetype(FONT, 60)
f_h2 = ImageFont.truetype(FONT, 40)
dr.text((540, 200), "EMMANUEL CORELS ACADEMY", font=f_brand, fill=(220, 236, 255, 255), anchor="mm")
dr.text((540, 290), "NAIVE RETRIEVER MISSED IT", font=f_h1, fill=(248, 250, 252, 255), anchor="mm")
dr.text((540, 365), "SCORE RETRIEVAL WITH A GOLDEN DATASET", font=f_h2, fill=(186, 242, 214, 255), anchor="mm")
bg_png = BASE / "short_bg_1080x1920.png"
bg.save(bg_png)

# filled terminal scenes: naive endless retries, three providers, flaky recovery, bounded give-up, version mismatch
# Start the animated scene after its elements are on screen (last node enters at 6s).
parts = [(SCENES / "b03b.mp4", 4.0), (SCENES / "short_motion.mp4", 7.0), (SCENES / "b08a.mp4", 4.0),
         (SCENES / "b09a.mp4", 4.0), (SCENES / "b11a.mp4", 6.0)]
cuts = [0.0, SHORT_DUR * 0.22, SHORT_DUR * 0.46, SHORT_DUR * 0.66, SHORT_DUR * 0.84, SHORT_DUR]
durs = [cuts[i + 1] - cuts[i] for i in range(5)]
inputs = []
for (clip, off), d in zip(parts, durs):
    inputs += ["-ss", f"{off:.2f}", "-t", f"{d + 0.3:.3f}", "-i", str(clip)]
fc = []
for i, d in enumerate(durs):
    fc.append(f"[{i}:v]scale=1040:-2:flags=lanczos,fps=30,setsar=1,tpad=stop_mode=clone:stop_duration=1.0,trim=duration={d:.3f},setpts=PTS-STARTPTS[v{i}]")
fc.append("[v0][v1][v2][v3][v4]concat=n=5:v=1:a=0[vout]")
reel = SCENES / "short_reel.mp4"
subprocess.run(["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", ";".join(fc), "-map", "[vout]", "-an",
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-threads", "2", "-pix_fmt", "yuv420p", str(reel)], check=True)

out_short = BASE / "lesson37_short.mp4"
subprocess.run([
    "ffmpeg", "-y", "-v", "error",
    "-loop", "1", "-t", f"{SHORT_DUR:.3f}", "-i", str(bg_png),
    "-i", str(reel),
    "-loop", "1", "-t", "0.40", "-i", str(BASE / "thumb_9x16.jpg"),
    "-i", str(SHORT_WAV),
    "-filter_complex",
    "[1:v]pad=1040:ih+0:0:0[clip];[0:v][clip]overlay=20:640:shortest=1[comp];"
    f"[comp]ass={ass_path}[sub];"
    "[2:v]scale=1080:1920:flags=lanczos,setsar=1[cov];"
    "[sub][cov]overlay=0:0:enable='between(t,0,0.40)'[vout]",
    "-map", "[vout]", "-map", "3:a",
    "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-threads", "2",
    "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
    "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart",
    "-t", f"{SHORT_DUR:.3f}", str(out_short)
], check=True)

frames = []
for name, ts in [("short_cover.jpg", 0.15), ("short_start.jpg", 2.0), ("short_mid.jpg", SHORT_DUR * 0.42),
                 ("short_climax.jpg", SHORT_DUR * 0.72), ("short_end.jpg", max(0.5, SHORT_DUR - 1.5))]:
    fp = QA / name
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{ts:.2f}", "-i", str(out_short), "-frames:v", "1", str(fp)], check=True)
    frames.append(Image.open(fp).resize((360, 640), Image.LANCZOS))
strip = Image.new("RGB", (360 * 5, 640), (0, 0, 0))
for i, im in enumerate(frames):
    strip.paste(im, (i * 360, 0))
strip.save(QA / "short_5frame_strip.jpg", "JPEG", quality=88)
print("SHORT BUILT:", out_short, flush=True)
