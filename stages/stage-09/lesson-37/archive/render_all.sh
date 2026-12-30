#!/bin/bash
cd /workspace/ai-agents-2027/lesson37
mkdir -p logs scenes
date +%s > logs/render_start
rm -f logs/render_fail logs/render_done
printf '%s
' b02 b04 b05 b12 b13 short_motion | xargs -P 3 -I{} sh -c 'python3 render_beats.py {} > logs/beat_{}.log 2>&1 || echo FAIL {} >> logs/render_fail'
date +%s > logs/render_end
echo DONE > logs/render_done
