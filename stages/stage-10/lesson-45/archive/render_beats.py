#!/usr/bin/env python3
"""Render one Lesson 17 beat directly to its final, stream-copy-compatible 4K clip.

Terminal beats are live xterm captures recorded by live/record_live_terminals.py.
real captured command output (gt/cmd), commands typed character by character and run
slightly behind the spoken cue. The logo badge is composited in the same encode.
Every clip is encoded exactly once with stream_copy_encode_args() and exactly
exact_beat_frames(start, end) frames. Motion beats are rendered by tools/cdp_capture_local.mjs
(badge + same encode args). No prep or reframe pass follows.
"""
import json, os, subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, "/workspace/eca-bot-hub/shared/scripts")
from eca_render_engine import stream_copy_encode_args, exact_beat_frames

BASE = Path("/workspace/ai-agents-2027/lesson45")
GT = BASE / "gt/cmd"
OUT = BASE / "scenes"
OUT.mkdir(exist_ok=True)
FPS = 30
BADGE = Image.open("/workspace/ollama-tutorial/logo_badge_4k.png").convert("RGBA").resize((240, 240), Image.LANCZOS)
FONT_PATH = "/usr/share/fonts/truetype/sand-box/google/Cascadia Code/CascadiaCode-VariableFont_wght.ttf"
FS = 34
FONT = ImageFont.truetype(FONT_PATH, FS)
CW = FONT.getlength("M")
LH = 46
# Centered window, fully inside the frame.
WW, WH = 3480, 1880
WX, WY = (3840 - WW) // 2, (2160 - WH) // 2
BAR = 76
PADX, PADY = 44, 30
COLS = int((WW - 2 * PADX) // CW)
ROWS = int((WH - BAR - 2 * PADY) // LH)
PROMPT = "corels@ecacademy-lab:~/lesson-45$ "

C_FG = (226, 234, 246)
C_PROMPT_U = (80, 220, 130)
C_PROMPT_P = (96, 165, 250)
C_DIM = (140, 152, 172)
C_CMD = (255, 255, 255)
C_FAIL = (255, 110, 110)
C_PASS = (110, 230, 150)
C_KEY = (125, 200, 255)
C_STR = (240, 200, 120)
C_NUM = (120, 130, 150)

def color_for(line):
    s = line.strip()
    if "FAIL" in line or "REJECTED" in line or "OVER" in line or "claimed_executed" in line:
        return None
    if s.startswith("#"):
        return C_KEY
    return C_FG

def draw_line(dr, x, y, line, base):
    """Draw one terminal line with simple token coloring (FAIL/PASS/REJECTED/ACCEPTED)."""
    import re
    parts = re.split(r"(\bFAIL\b|\bPASS\b|REJECTED|ACCEPTED|-> OVER)", line)
    cx = x
    for p in parts:
        if not p:
            continue
        col = base
        if p == "FAIL" or p == "REJECTED" or p == "-> OVER":
            col = C_FAIL
        elif p == "PASS" or p == "ACCEPTED":
            col = C_PASS
        elif base == C_FG and line.lstrip()[:1].isdigit() and p == parts[0]:
            col = C_FG
        dr.text((cx, y), p, font=FONT, fill=col)
        cx += FONT.getlength(p)

def wrap(line):
    line = line.replace("\t", "    ")
    if len(line) <= COLS:
        return [line]
    indent = len(line) - len(line.lstrip()) + 4
    out = []
    rest = line
    first = True
    while len(rest) > COLS:
        cut = rest.rfind(" ", 0, COLS)
        if cut <= indent:
            cut = COLS
        out.append(rest[:cut])
        rest = " " * indent + rest[cut:].lstrip()
        first = False
    out.append(rest)
    return out

class Screen:
    def __init__(self):
        self.lines = []  # (kind, text) kind: prompt/cmd/out

    def clone(self):
        s = Screen(); s.lines = list(self.lines); return s

def render_screen(screen, highlights=(), cursor=False, banner=None):
    img = WALL.copy()
    dr = ImageDraw.Draw(img, "RGBA")
    dr.rounded_rectangle((WX + 14, WY + 18, WX + WW + 14, WY + WH + 18), 26, fill=(0, 0, 0, 110))
    dr.rounded_rectangle((WX, WY, WX + WW, WY + WH), 26, fill=(11, 17, 28, 255), outline=(70, 90, 120, 255), width=3)
    dr.rounded_rectangle((WX, WY, WX + WW, WY + BAR + 20), 26, fill=(24, 32, 48, 255))
    dr.rectangle((WX, WY + BAR - 6, WX + WW, WY + BAR), fill=(24, 32, 48, 255))
    for i, c in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        dr.ellipse((WX + 34 + i * 44, WY + 24, WX + 62 + i * 44, WY + 52), fill=c)
    tf = ImageFont.truetype(FONT_PATH, 30)
    title = "corels@ecacademy-lab: ~/lesson-45"
    dr.text((WX + WW / 2, WY + 38), title, font=tf, fill=(190, 200, 216), anchor="mm")
    # flatten and wrap, keep mapping from logical line index to rows
    rows = []
    for idx, (kind, text) in enumerate(screen.lines):
        for w in wrap(text):
            rows.append((idx, kind, w))
    rows = rows[-ROWS:]
    y0 = WY + BAR + PADY
    hl = set(highlights)
    for r, (idx, kind, text) in enumerate(rows):
        y = y0 + r * LH
        if idx in hl:
            dr.rounded_rectangle((WX + PADX - 14, y - 4, WX + WW - PADX + 14, y + LH - 6), 8,
                                 fill=(250, 204, 21, 40), outline=(250, 204, 21, 200), width=3)
        x = WX + PADX
        if kind == "prompt":
            # text = command (possibly partial) ; draw prompt prefix
            dr.text((x, y), "corels@ecacademy-lab", font=FONT, fill=C_PROMPT_U)
            x2 = x + FONT.getlength("corels@ecacademy-lab")
            dr.text((x2, y), ":~/lesson-45$ ", font=FONT, fill=C_PROMPT_P)
            x3 = x2 + FONT.getlength(":~/lesson-45$ ")
            dr.text((x3, y), text, font=FONT, fill=C_CMD)
            if cursor and r == len(rows) - 1:
                cxp = x3 + FONT.getlength(text)
                dr.rectangle((cxp + 2, y + 4, cxp + CW, y + LH - 10), fill=(220, 230, 245))
        else:
            base = color_for(text)
            draw_line(dr, x, y, text, base or C_FG)
    if cursor and (not rows or rows[-1][1] != "prompt"):
        pass
    if banner:
        bf = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 64)
        tw = dr.textlength(banner, font=bf)
        bx1 = WX + WW - tw - 120
        by1 = WY + WH - 190
        dr.rounded_rectangle((bx1, by1, bx1 + tw + 80, by1 + 110), 22, fill=(15, 23, 42, 235), outline=(250, 204, 21, 255), width=4)
        dr.text((bx1 + 40, by1 + 55), banner, font=bf, fill=(253, 224, 71), anchor="lm")
    img.paste(BADGE, (3840 - 240 - 44, 2160 - 240 - 40), BADGE)
    return img

def cmd_text(cid):
    return (GT / f"{cid}.cmd").read_text()

def cmd_out(cid):
    return (GT / f"{cid}.out").read_text().rstrip("\n").split("\n")

def build_states(beat):
    """Return list of (time, Screen, highlights, banner) sorted by time, relative to beat start."""
    scr = Screen()
    states = []
    for ev in beat["events"]:
        kind = ev[0]
        if kind == "prime":
            cid = ev[1]
            scr.lines.append(("prompt", cmd_text(cid)))
            scr.lines += [("out", l) for l in cmd_out(cid)]
        elif kind == "prime_prompt":
            scr.lines.append(("prompt", ""))
        elif kind == "run":
            _, cid, t_enter = ev[0], ev[1], float(ev[2])
            cmd = cmd_text(cid)
            typing = len(cmd) / 26.0
            t_start = max(0.0, t_enter - typing - 0.3)
            # remove trailing empty prompt if primed
            if scr.lines and scr.lines[-1] == ("prompt", ""):
                scr.lines.pop()
            steps = max(1, int(typing * 10))
            for k in range(steps + 1):
                n = int(round(len(cmd) * k / steps))
                s = scr.clone(); s.lines.append(("prompt", cmd[:n]))
                states.append((t_start + typing * k / steps, s, (), None, True))
            s = scr.clone(); s.lines.append(("prompt", cmd))
            states.append((t_enter + 0.25, s, (), None, False))
            scr = s.clone()
            scr.lines += [("out", l) for l in cmd_out(cid)]
            states.append((t_enter + 0.3, scr.clone(), (), None, False))
        elif kind == "show":
            _, cid, t = ev
            scr.lines.append(("prompt", cmd_text(cid)))
            scr.lines += [("out", l) for l in cmd_out(cid)]
            states.append((float(t), scr.clone(), (), None, False))
        elif kind == "clear_show":
            _, cid, t = ev
            scr = Screen()
            scr.lines.append(("prompt", cmd_text(cid)))
            scr.lines += [("out", l) for l in cmd_out(cid)]
            states.append((float(t), scr.clone(), (), None, False))
        elif kind == "hl":
            _, t, needles = ev[0], float(ev[1]), ev[2]
            idxs = []
            for n in needles:
                for i, (k, txt) in enumerate(scr.lines):
                    if n in txt and i not in idxs:
                        idxs.append(i)
                        if len(needles) > 0 and not ev[3] if len(ev) > 3 else False:
                            break
            states.append((t, scr.clone(), tuple(idxs), None, False))
        elif kind == "banner":
            _, t, text = ev
            states.append((float(t), scr.clone(), (), text, False))
        elif kind == "unbanner":
            states.append((float(ev[1]), scr.clone(), (), None, False))
    states.sort(key=lambda s: s[0])
    return scr, states

def render_terminal(beat, frames, out):
    primed, states = build_states(beat)
    # initial state: primed screen
    init = Screen()
    for ev in beat["events"]:
        if ev[0] == "prime":
            init.lines.append(("prompt", cmd_text(ev[1])))
            init.lines += [("out", l) for l in cmd_out(ev[1])]
        elif ev[0] == "prime_prompt":
            init.lines.append(("prompt", ""))
    timeline = [(0.0, init, (), None, False)]
    cur_hl, cur_banner = (), None
    for t, s, hl, banner, typing in states:
        if not typing and not hl and banner is None:
            pass
        timeline.append((t, s, hl, banner, typing))
    # carry highlights/banner forward across typing states
    fixed = []
    hl, banner = (), None
    for t, s, h, b, typing in timeline:
        if typing:
            fixed.append((t, s, hl, banner, True))
        else:
            # hl events carry hl; others keep previous unless explicit
            fixed.append((t, s, h, b, False))
    # Simpler: recompute highlight persistence explicitly
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "3840x2160",
                           "-r", str(FPS), "-i", "-", "-vf", "setsar=1",
                           *stream_copy_encode_args(crf=19, threads=2), "-x264-params", "chromaloc=1",
                           "-frames:v", str(frames), str(out)], stdin=subprocess.PIPE)
    cache = {}
    # Build persistence: hl/banner events set state; run/show events keep highlights until next hl/show
    hl, banner = (), None
    seq = []
    si = 0
    events_sorted = states
    for t, s, h, b, typing in states:
        seq.append([t, s, h, b, typing])
    # persistence rules
    persist = []
    hl, banner = (), None
    idx_events = 0
    # We tag events: hl sets hl; banner sets banner; show/clear_show/run reset hl
    ev_iter = []
    for ev in beat["events"]:
        ev_iter.append(ev)
    # Instead of mapping, encode persistence by replaying events in order with states aligned.
    # Simpler approach: states list entries for hl carry hl; for banner carry banner; run/show reset.
    hl, banner = (), None
    timeline2 = [(0.0, init, (), None)]
    k = 0
    # Reconstruct by walking events in the same order build_states appended them.
    for ev in beat["events"]:
        kind = ev[0]
        if kind == "run":
            hl = ()
            cid, t_enter = ev[1], float(ev[2])
            cmd = cmd_text(cid)
            typing = len(cmd) / 26.0
            steps = max(1, int(typing * 10))
            count = steps + 1 + 2
        elif kind in ("show", "clear_show"):
            hl = (); count = 1
        elif kind == "hl":
            count = 1
        elif kind in ("banner", "unbanner"):
            count = 1
        else:
            count = 0
        for _ in range(count):
            t, s, h, b, typing = states[k]; k += 1
            if kind == "hl":
                hl = h
            elif kind == "banner":
                banner = b
            elif kind == "unbanner":
                banner = None
            timeline2.append((t, s, hl, banner))
    timeline2.sort(key=lambda x: x[0])
    j = 0
    for f in range(frames):
        t = f / FPS
        while j + 1 < len(timeline2) and timeline2[j + 1][0] <= t + 1e-6:
            j += 1
        _, s, h, b = timeline2[j]
        key = (id(s), h, b)
        if key not in cache:
            cache[key] = render_screen(s, h, cursor=False, banner=b).tobytes()
        ff.stdin.write(cache[key])
    ff.stdin.close()
    if ff.wait() != 0:
        raise SystemExit(f"ffmpeg failed for {beat['id']}")

def render_outro(frames, out):
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-loop", "1", "-i", "/workspace/ollama-tutorial/outro_4k.png",
                    "-vf", "scale=3840:2160:flags=lanczos,setsar=1,format=yuv420p", "-frames:v", str(frames),
                    *stream_copy_encode_args(crf=19, threads=2), "-x264-params", "chromaloc=1", str(out)], check=True)

def render_recap(beat, frames, out):
    """Montage of real frames from earlier final beat clips, hard cuts, badge already baked in."""
    segs = beat["segments"]  # list of [clip_id, offset_s]
    n = len(segs)
    per = [frames // n] * n
    per[-1] += frames - sum(per)
    inputs = []
    fc = []
    for i, ((cid, off), cnt) in enumerate(zip(segs, per)):
        inputs += ["-ss", f"{off:.3f}", "-i", str(OUT / f"{cid}.mp4")]
        fc.append(f"[{i}:v]fps=30,scale=3840:2160,setsar=1,tpad=stop_mode=clone:stop_duration=2,trim=end_frame={cnt},setpts=PTS-STARTPTS[v{i}]")
    fc.append("".join(f"[v{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=0,format=yuv420p[v]")
    subprocess.run(["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", ";".join(fc), "-map", "[v]",
                    "-frames:v", str(frames), *stream_copy_encode_args(crf=19, threads=2), "-x264-params", "chromaloc=1", str(out)], check=True)

def motion_worker_choices():
    """Use 3 workers when this is the only motion render; otherwise 2 so three concurrent scenes stay near 6 cores."""
    others = 0
    me = os.getpid()
    for proc in Path("/proc").iterdir():
        if not proc.name.isdigit() or int(proc.name) == me:
            continue
        try:
            cmd = (proc / "cmdline").read_bytes().replace(b"\x00", b" ").decode("utf-8", "ignore")
        except Exception:
            continue
        if "render_beats.py" not in cmd:
            continue
        try:
            cwd = str((proc / "cwd").resolve())
        except Exception:
            cwd = ""
        if "lesson45" in cmd or "lesson45" in cwd:
            others += 1
    return ("3", "2") if others == 0 else ("2",)


def main():
    beats = json.loads((BASE / "beats_plan.json").read_text())["beats"]
    if "short_motion" in sys.argv[1:]:
        out = OUT / "short_motion.mp4"
        frames = 660
        last_err = None
        for workers in motion_worker_choices():
            if out.exists():
                out.unlink()
            try:
                subprocess.run(["node", str(BASE / "tools/cdp_capture_local.mjs"), "--spec", str(BASE / "specs/short_motion.json"),
                                "--out", str(out), "--workers", workers, "--frames", str(frames),
                                "--offset", "0.0", "--badge", "/workspace/ollama-tutorial/logo_badge_4k.png"], check=True,
                               stdout=subprocess.DEVNULL)
                got = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=nb_frames", "-of", "csv=p=0", str(out)], text=True, capture_output=True)
                val = (got.stdout or "").strip().rstrip(",")
                if not (val.isdigit() and int(val) == frames):
                    raise RuntimeError(f"short_motion incomplete: {val}/{frames} frames")
                print(f"rendered short_motion motion frames={frames}", flush=True)
                last_err = None
                break
            except Exception as exc:
                last_err = exc
                if out.exists():
                    out.unlink()
                print(f"motion short_motion failed with workers={workers}: {exc}", flush=True)
        if last_err is not None:
            raise last_err
        return
    ids = sys.argv[1:]
    force = "--force" in ids
    ids = [i for i in ids if i != "--force"]
    for b in beats:
        if ids and b["id"] not in ids:
            continue
        out = OUT / f"{b['id']}.mp4"
        frames = exact_beat_frames(b["start"], b["end"])
        if out.exists() and not force and not ids:
            got = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=nb_frames", "-of", "csv=p=0", str(out)], text=True).strip().rstrip(",")
            if got.isdigit() and int(got) == frames:
                print(f"cached {b['id']} ({frames} frames)", flush=True)
                continue
        if b["kind"] == "terminal":
            raise SystemExit(f"{b['id']} is a terminal beat; record it with live/record_live_terminals.py")
        elif b["kind"] == "motion":
            def _frames(path):
                if not path.exists():
                    return -1
                got = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=nb_frames", "-of", "csv=p=0", str(path)], text=True, capture_output=True)
                val = (got.stdout or "").strip().rstrip(",")
                return int(val) if val.isdigit() else -1
            last_err = None
            for workers in motion_worker_choices():
                if out.exists():
                    out.unlink()
                try:
                    subprocess.run(["node", str(BASE / "tools/cdp_capture_local.mjs"), "--spec", str(BASE / b["spec"]),
                                    "--out", str(out), "--workers", workers, "--frames", str(frames),
                                    "--offset", str(b.get("offset", 0.0)),
                                    "--badge", "/workspace/ollama-tutorial/logo_badge_4k.png"], check=True,
                                   stdout=subprocess.DEVNULL)
                    got = _frames(out)
                    if got != frames:
                        raise RuntimeError(f"{b['id']} incomplete: {got}/{frames} frames")
                    last_err = None
                    break
                except Exception as exc:
                    last_err = exc
                    if out.exists():
                        out.unlink()
                    partial = Path(str(out) + ".partial.mp4")
                    if partial.exists():
                        partial.unlink()
                    print(f"motion {b['id']} failed with workers={workers}: {exc}", flush=True)
            if last_err is not None:
                raise last_err
        elif b["kind"] == "outro":
            render_outro(frames, out)
        elif b["kind"] == "recap":
            render_recap(b, frames, out)
        print(f"rendered {b['id']} {b['kind']} frames={frames}", flush=True)

if __name__ == "__main__":
    main()
