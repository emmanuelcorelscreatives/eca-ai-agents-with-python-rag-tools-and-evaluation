#!/bin/bash
cd /workspace/ai-agents-2027/lesson38
rm -f logs/rerecord_fail
worker() {
  for id in "$@"; do
    python3 live/record_live_terminals.py "$id" auto 28 148x30 > "logs/live_$id.log" 2>&1 || echo "FAIL $id" >> logs/rerecord_fail
  done
}
worker b01a b03c &
worker b01b b03d &
wait
echo rerecord_done
