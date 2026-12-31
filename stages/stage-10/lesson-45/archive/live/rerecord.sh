#!/bin/bash
cd /workspace/ai-agents-2027/lesson45
rm -f logs/rerecord_fail
worker() {
  for id in "$@"; do
    python3 live/record_live_terminals.py "$id" auto 26 148x36 > "logs/live_$id.log" 2>&1 || echo "FAIL $id" >> logs/rerecord_fail
  done
}
worker b06a b06c b07b b07d &
worker b06b b07a b07c &
wait
echo rerecord_done
