#!/bin/bash
# Phase 2 driver: for each C fault copy, answer cases, check properties, render TOML. Logs to <fault>/runs/.
cd "$(dirname "$0")"
echo "log: each fault's runs/ folder"
for f in C-fault-1 C-fault-2 C-fault-3 C-fault-4; do
  (
    cd $f
    ./run.sh answer src/answer.py >/dev/null 2>&1
    ./run.sh props src/props.py >/dev/null 2>&1
    perl -e 'alarm 120; exec @ARGV' <repo>/.venv/bin/python src/report.py > runs/report.out 2>&1
    echo "$(date -u +%FT%TZ) DONE rc=$?" >> runs/DONE
  ) &
done
wait
echo "$(date -u +%FT%TZ) all faults DONE"
