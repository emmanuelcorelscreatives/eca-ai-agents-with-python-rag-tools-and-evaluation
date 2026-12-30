#!/bin/bash
cd /workspace/ai-agents-2027/lesson32
mkdir -p logs scenes
date +%s > logs/live_start
rm -f logs/live_fail logs/live_done
worker() {
  for id in "$@"; do
    python3 live/record_live_terminals.py "$id" auto 28 148x30 > "logs/live_$id.log" 2>&1 || echo "FAIL $id" >> logs/live_fail
  done
}
worker b01a b03b b06b b07b b08b b10a b11a b11a2 &
worker b01b b03a b06a b07a b08a b09 b10b b11b &
worker b11c &
wait
date +%s > logs/live_end
echo DONE > logs/live_done
