#!/usr/bin/env bash
# Snapshot-date sensitivity check: rerun the baseline (determinism), then two other dates.
set -uo pipefail
cd "$(dirname "$0")/.."
for d in 2024-09-01 2024-07-15 2024-10-15; do
  SNAPSHOT=$d bash pipeline/run_replication.sh DiffInDiffBorusyak > "logs/sensitivity_$d.log" 2>&1
  echo "EXIT=$?" >> "logs/sensitivity_$d.log"
done
echo ALL_DONE > logs/sensitivity_done.txt
