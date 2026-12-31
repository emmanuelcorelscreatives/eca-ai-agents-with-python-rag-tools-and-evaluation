#!/bin/bash
cd /workspace/ai-agents-2027/lesson40
mkdir -p logs scenes
date +%s > logs/live_start
rm -f logs/live_fail logs/live_done
worker() {
  for id in "$@"; do
    geom="148x30"
    rows=28
    case "$id" in
      b06a|b06b|b06c|b06d|b07a|b07b|b07c|b07d|b07e|b11d) geom="148x36"; rows=26 ;;
    esac
    python3 live/record_live_terminals.py "$id" auto $rows $geom > "logs/live_$id.log" 2>&1 || echo "FAIL $id" >> logs/live_fail
  done
}
worker b01a b03b b03d b06b b06d b07b b07d b08a b08c b09b b11a b11c &
worker b01b b03a b03c b06a b06c b07a b07c b07e b08b b09a b10 b11b b11d &
wait
date +%s > logs/live_end
echo DONE > logs/live_done
