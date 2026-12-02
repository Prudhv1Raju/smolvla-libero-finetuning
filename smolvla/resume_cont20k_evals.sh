#!/usr/bin/env bash
# Finish the cont20k checkpoint evals after the interrupted run (laptop shut down mid-eval, 2026-10-21).
# The 20k checkpoint already has tasks 1-6 (ids 0-5) logged in ~/vla/cont20k.log: 3,3,2,1,2,3 = 14/18.
# Same protocol as every other eval: LIBERO-Object, 3 episodes/task, seed 1000, n_action_steps=1.
#   1. 20k checkpoint, remaining tasks 7-10 (ids 6-9)
#   2. 10k, 15k, 5k checkpoints, all 10 tasks
# Progress: ~/vla/cont20k_evals.log   Finished marker: ~/vla/cont20k_evals.done
LAB="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CK=~/vla/train/cont20k/checkpoints
LOG=~/vla/cont20k_evals.log
DONE=~/vla/cont20k_evals.done
rm -f "$DONE"

run() {  # run <step> <task_ids>
  echo "[$(date '+%F %T')] EVAL checkpoint $1 tasks=${2:-all}"
  bash "$LAB/eval_libero.sh" libero_object "$2" 3 "$CK/$1/pretrained_model" --policy.n_action_steps=1
  local rc=$?
  echo "[$(date '+%F %T')] EVAL $1 exit=$rc"
  RESULTS="$RESULTS $1:$rc"
}

{
  echo "[$(date '+%F %T')] RESUME_EVALS start"
  RESULTS=""
  run 020000 "[6,7,8,9]"
  run 010000 ""
  run 015000 ""
  run 005000 ""
  echo "$RESULTS" > "$DONE"
  echo "[$(date '+%F %T')] RESUME_EVALS_DONE"
} >> "$LOG" 2>&1
