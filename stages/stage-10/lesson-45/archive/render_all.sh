#!/bin/bash
cd /workspace/ai-agents-2027/lesson45
mkdir -p logs scenes
date +%s > logs/render_start
rm -f logs/render_fail logs/render_done
printf '%s
' b02 b04 b05 | xargs -P 3 -I{} sh -c 'python3 render_beats.py {} > logs/beat_{}.log 2>&1 || echo FAIL {} >> logs/render_fail'
printf '%s
' b13 short_motion | xargs -P 2 -I{} sh -c 'python3 render_beats.py {} > logs/beat_{}.log 2>&1 || echo FAIL {} >> logs/render_fail'
printf '%s
' b14 b15 | xargs -P 2 -I{} sh -c 'python3 render_beats.py {} > logs/beat_{}.log 2>&1 || echo FAIL {} >> logs/render_fail'
date +%s > logs/render_end
echo DONE > logs/render_done
