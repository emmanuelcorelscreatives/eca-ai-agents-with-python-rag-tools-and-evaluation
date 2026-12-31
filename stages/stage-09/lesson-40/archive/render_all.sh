#!/bin/bash
cd /workspace/ai-agents-2027/lesson40
mkdir -p logs scenes
date +%s > logs/render_start
rm -f logs/render_fail logs/render_done
printf '%s\n' b02 b04 b05 | xargs -P 3 -I{} sh -c 'python3 render_beats.py {} > logs/beat_{}.log 2>&1 || echo FAIL {} >> logs/render_fail'
printf '%s\n' b12 short_motion | xargs -P 2 -I{} sh -c 'python3 render_beats.py {} > logs/beat_{}.log 2>&1 || echo FAIL {} >> logs/render_fail'
python3 render_beats.py b13 > logs/beat_b13.log 2>&1 || echo FAIL b13 >> logs/render_fail
python3 render_beats.py b14 > logs/beat_b14.log 2>&1 || echo FAIL b14 >> logs/render_fail
date +%s > logs/render_end
echo DONE > logs/render_done
