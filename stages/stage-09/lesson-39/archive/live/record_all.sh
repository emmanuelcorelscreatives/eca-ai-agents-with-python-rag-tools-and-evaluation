#!/bin/bash
cd /workspace/ai-agents-2027/lesson39
mkdir -p logs scenes
date +%s > logs/live_start
rm -f logs/live_fail logs/live_done
worker() {
  for id in "$@"; do
    python3 live/record_live_terminals.py "$id" auto 28 148x30 > "logs/live_$id.log" 2>&1 || echo "FAIL $id" >> logs/live_fail
  done
}
worker b01a b03b b03d b03f b06b b07a b07c b08a b08c b09b b09d b10 b11b b11d &
worker b01b b03a b03c b03e b06a b06c b07b b07d b08b b09a b09c b09e b11a b11c &
wait
date +%s > logs/live_end
echo DONE > logs/live_done
