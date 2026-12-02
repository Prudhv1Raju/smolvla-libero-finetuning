#!/usr/bin/env bash
# Evaluate the plus15k checkpoints (LIBERO-Plus fine-tune from cont20k +10k). The first attempt was cut off by a
# restart after 6 tasks of the 15k checkpoint, so 15k is re-run in full for a clean result.
# Same protocol as every other eval: LIBERO-Object, 3 episodes/task, seed 1000, n_action_steps=1.
# Waits (up to 8 h) for AC power first, because evals on battery would drain it.
# Progress: ~/vla/plus15k_evals.log   Finished marker: ~/vla/plus15k_evals.done
LAB="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CK=~/vla/train/plus15k/checkpoints
LOG=~/vla/plus15k_evals.log
DONE=~/vla/plus15k_evals.done
rm -f "$DONE"

on_battery() { [ "$(powershell.exe -NoProfile -Command '(Get-CimInstance Win32_Battery).BatteryStatus' 2>/dev/null | tr -d '\r ')" = "1" ]; }

{
  echo "[$(date '+%F %T')] PLUS_EVALS start"
  waited=0
  while on_battery && [ $waited -lt 480 ]; do
    [ $((waited % 15)) -eq 0 ] && echo "[$(date '+%F %T')] WAITING_FOR_AC (on battery, ${waited} min so far)"
    sleep 60; waited=$((waited + 1))
  done
  on_battery && { echo "evals=skipped reason=on_battery" > "$DONE"; echo "[$(date '+%F %T')] PLUS_EVALS_DONE"; exit 1; }
  echo "[$(date '+%F %T')] on AC power, starting evals"

  RESULTS=""
  for STEP in 015000 010000 005000; do
    echo "[$(date '+%F %T')] EVAL checkpoint $STEP"
    bash "$LAB/eval_libero.sh" libero_object "" 3 "$CK/$STEP/pretrained_model" --policy.n_action_steps=1
    rc=$?
    echo "[$(date '+%F %T')] EVAL $STEP exit=$rc"
    RESULTS="$RESULTS $STEP:$rc"
  done
  echo "$RESULTS" > "$DONE"
  echo "[$(date '+%F %T')] PLUS_EVALS_DONE"
} >> "$LOG" 2>&1
