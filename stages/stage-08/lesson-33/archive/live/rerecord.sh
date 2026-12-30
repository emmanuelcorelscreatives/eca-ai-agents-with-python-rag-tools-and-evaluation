#!/bin/bash
cd /workspace/ai-agents-2027/lesson33
rm -f logs/rerecord_fail
worker() {
  for id in "$@"; do
    python3 live/record_live_terminals.py "$id" auto 28 148x30 > "logs/live_$id.log" 2>&1 || echo "FAIL $id" >> logs/rerecord_fail
  done
}
worker b01a b03a b09 b11a b11d &
worker b01b b03b b10 b11b &
worker b11c &
wait
echo rerecord_done
