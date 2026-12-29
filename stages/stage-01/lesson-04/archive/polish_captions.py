#!/usr/bin/env python3
"""Restore script wording in Whisper captions while keeping Whisper cue timings."""
import difflib, json, re
from pathlib import Path
BASE = Path('/workspace/ai-agents-2027/lesson04')
plan = json.loads((BASE / 'narration_plan.json').read_text())
scenes = plan['scenes'] if isinstance(plan, dict) else plan
script = ' '.join((s.get('narration') or s.get('text') or '') for s in scenes)
sw = script.split()

def norm(w):
    return re.sub(r"[^a-z0-9]", "", w.lower())

def parse_srt(text):
    cues = []
    for block in re.split(r'\n\s*\n', text.strip()):
        lines = block.splitlines()
        if len(lines) >= 3:
            cues.append([lines[1], lines[2:]])
    return cues

cues = parse_srt((BASE / 'lesson04.srt').read_text())
toks = []  # (cue_idx, word)
for ci, (_, lines) in enumerate(cues):
    for w in ' '.join(lines).split():
        toks.append([ci, w])
sm = difflib.SequenceMatcher(None, [norm(w) for w in sw], [norm(t[1]) for t in toks], autojunk=False)
new = [[] for _ in cues]
for tag, i1, i2, j1, j2 in sm.get_opcodes():
    if tag == 'equal':
        for k in range(j2 - j1):
            ci = toks[j1 + k][0]
            new[ci].append(sw[i1 + k])
    elif tag == 'replace':
        src = sw[i1:i2]
        dst_cues = [toks[j][0] for j in range(j1, j2)]
        if len(src) == len(dst_cues):
            for w, ci in zip(src, dst_cues):
                new[ci].append(w)
        else:
            # distribute script words across the caption cues of this span, in order
            n = len(dst_cues)
            for k, w in enumerate(src):
                ci = dst_cues[min(n - 1, k * n // max(1, len(src)))]
                new[ci].append(w)
    elif tag == 'delete':
        # script words missing from captions: attach to nearest caption cue
        ci = toks[min(j1, len(toks) - 1)][0] if j1 < len(toks) else toks[-1][0]
        if j1 > 0 and j1 >= len(toks):
            ci = toks[-1][0]
        new[ci].extend(sw[i1:i2])
    elif tag == 'insert':
        pass  # caption-only words are dropped in favor of the script

def wrap(words):
    text = ' '.join(words)
    if len(text) <= 84:
        return [text]
    lines, cur = [], ''
    for w in words:
        if cur and len(cur) + 1 + len(w) > 84:
            lines.append(cur); cur = w
        else:
            cur = (cur + ' ' + w).strip()
    if cur: lines.append(cur)
    return lines

out = []
for i, ((ts, _), words) in enumerate(zip(cues, new), 1):
    out.append(f"{i}\n{ts}\n" + '\n'.join(wrap(words)))
srt = '\n\n'.join(out) + '\n'
(BASE / 'lesson04.srt').write_text(srt)
vtt = 'WEBVTT\n\n' + re.sub(r'(\d\d:\d\d:\d\d),(\d\d\d)', r'\1.\2', '\n\n'.join(out)) + '\n'
(BASE / 'lesson04.vtt').write_text(vtt)
joined = ' '.join(' '.join(w) for w in new)
print('cues', len(cues), 'script words', len(sw), 'caption words', len(joined.split()))
print('Emmanuel Corels', joined.count('Emmanuel Corels'), 'empty cues', sum(1 for w in new if not w))
sm2 = difflib.SequenceMatcher(None, [norm(w) for w in sw], [norm(w) for w in joined.split()], autojunk=False)
print('similarity', round(sm2.ratio(), 4))
