#!/usr/bin/env bash
# Test C: is the cont20k +10k checkpoint (93.3% on 30 episodes, seed 1000) really better than +20k (66.7%)?
# Re-test both with a new seed (2000) and 10 episodes per task = 100 episodes each, LIBERO-Object,
# n_action_steps=1. Episodes 4-10 of each task use starting layouts never used in the seed-1000 tests.
# Waits (up to 8 h) for AC power first.
# Progress: ~/vla/retest_seed2000.log   Finished marker: ~/vla/retest_seed2000.done
LAB="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CK=~/vla/train/cont20k/checkpoints
LOG=~/vla/retest_seed2000.log
DONE=~/vla/retest_seed2000.done
rm -f "$DONE"

on_battery() { [ "$(powershell.exe -NoProfile -Command '(Get-CimInstance Win32_Battery).BatteryStatus' 2>/dev/null | tr -d '\r ')" = "1" ]; }

{
  echo "[$(date '+%F %T')] RETEST start"
  waited=0
  while on_battery && [ $waited -lt 480 ]; do
    [ $((waited % 15)) -eq 0 ] && echo "[$(date '+%F %T')] WAITING_FOR_AC (on battery, ${waited} min so far)"
    sleep 60; waited=$((waited + 1))
  done
  on_battery && { echo "evals=skipped reason=on_battery" > "$DONE"; echo "[$(date '+%F %T')] RETEST_DONE"; exit 1; }
  echo "[$(date '+%F %T')] on AC power, starting evals"

  RESULTS=""
  for STEP in 010000 020000; do
    echo "[$(date '+%F %T')] EVAL checkpoint $STEP"
    SEED=2000 bash "$LAB/eval_libero.sh" libero_object "" 10 "$CK/$STEP/pretrained_model" --policy.n_action_steps=1
    rc=$?
    echo "[$(date '+%F %T')] EVAL $STEP exit=$rc"
    RESULTS="$RESULTS $STEP:$rc"
  done
  echo "$RESULTS" > "$DONE"
  echo "[$(date '+%F %T')] RETEST_DONE"
} >> "$LOG" 2>&1
