#!/usr/bin/env python3
"""Restore script wording in Whisper captions while keeping Whisper cue timings."""
import difflib, json, re
from pathlib import Path
BASE = Path('/workspace/ai-agents-2027/lesson20')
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

cues = parse_srt((BASE / 'lesson20.srt').read_text())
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
n = 0
for (ts, _), words in zip(cues, new):
    if not words or not ' '.join(words).strip():
        continue
    n += 1
    out.append(f"{n}\n{ts}\n" + '\n'.join(wrap(words)))
srt = '\n\n'.join(out) + '\n'
(BASE / 'lesson20.srt').write_text(srt)
vtt = 'WEBVTT\n\n' + re.sub(r'(\d\d:\d\d:\d\d),(\d\d\d)', r'\1.\2', '\n\n'.join(out)) + '\n'
(BASE / 'lesson20.vtt').write_text(vtt)
joined = ' '.join(' '.join(w) for w in new)
print('cues', len(cues), 'script words', len(sw), 'caption words', len(joined.split()))
print('Emmanuel Corels', joined.count('Emmanuel Corels'), 'empty cues', sum(1 for w in new if not w))
sm2 = difflib.SequenceMatcher(None, [norm(w) for w in sw], [norm(w) for w in joined.split()], autojunk=False)
print('similarity', round(sm2.ratio(), 4))


def _ts(s):
    s = s.strip().replace(',', '.')
    h, m, rest = s.split(':')
    return int(h) * 3600 + int(m) * 60 + float(rest)

def validate_cues(path):
    text = Path(path).read_text()
    body = text.split('\n', 1)[1] if text.startswith('WEBVTT') else text
    blocks = [b for b in re.split(r'\n\s*\n', body.strip()) if b.strip()]
    issues = []
    nums = []
    prev_end = None
    kept = []
    for b in blocks:
        lines = b.splitlines()
        if len(lines) >= 2 and '-->' in lines[1]:
            num = lines[0].strip(); timing = lines[1]; content = [ln for ln in lines[2:] if ln.strip()]
        elif lines and '-->' in lines[0]:
            num = None; timing = lines[0]; content = [ln for ln in lines[1:] if ln.strip()]
        else:
            issues.append('unparsed block')
            continue
        start_s, end_s = [x.strip() for x in timing.split('-->')]
        start, end = _ts(start_s), _ts(end_s.split()[0])
        txt = ' '.join(content).strip()
        if not txt:
            issues.append('empty cue ' + str(num))
            continue
        nums.append(num)
        if prev_end is not None and start + 1e-3 < prev_end:
            issues.append('overlap at ' + start_s)
        if prev_end is not None and start - prev_end > 2.0:
            issues.append('gap %.2fs before %s' % (start - prev_end, start_s))
        prev_end = end
        kept.append(txt)
    if nums and nums != [str(i) for i in range(1, len(nums) + 1)]:
        issues.append('numbering is not sequential')
    joined = ' '.join(kept)
    ratio = difflib.SequenceMatcher(None, [norm(w) for w in sw], [norm(w) for w in joined.split()], autojunk=False).ratio()
    if ratio < 0.98:
        issues.append('narration coverage %.3f below 0.98' % ratio)
    print('VALIDATE %s: cues=%d issues=%s' % (path, len(kept), issues))
    if issues:
        raise SystemExit('caption validation failed')

validate_cues(BASE / 'lesson20.srt')
validate_cues(BASE / 'lesson20.vtt')
