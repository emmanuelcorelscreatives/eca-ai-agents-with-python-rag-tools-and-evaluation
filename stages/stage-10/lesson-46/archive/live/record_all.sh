#!/bin/bash
cd /workspace/ai-agents-2027/lesson46
mkdir -p logs scenes
date +%s > logs/live_start
rm -f logs/live_fail logs/live_done
worker() {
  for id in "$@"; do
    geom="148x36"
    rows=28
    case "$id" in
      b06a|b06b|b06c|b06d|b07a|b07b|b07c|b08a|b08b|b08c|b09a|b09b|b09c|b13c) geom="148x40"; rows=24 ;;
    esac
    python3 live/record_live_terminals.py "$id" auto $rows $geom > "logs/live_$id.log" 2>&1 || echo "FAIL $id" >> logs/live_fail
  done
}
worker b01a b03b b06a b06d b07c b08c b09c b10c b11b b13a &
worker b01b b06b b07a b08a b09a b10a b10d b11c b13b &
worker b03a b06c b07b b08b b09b b10b b11a b12 b13c &
wait
date +%s > logs/live_end
echo DONE > logs/live_done
