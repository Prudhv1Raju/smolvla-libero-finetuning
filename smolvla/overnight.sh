#!/usr/bin/env bash
# Overnight job: fine-tune SmolVLA on LIBERO, then evaluate the final checkpoint on LIBERO-Object with the
# same protocol as the official-checkpoint baseline (10 tasks x 3 episodes, seed 1000, n_action_steps=1).
#   bash vla_lab/smolvla/overnight.sh <run_name> [steps] [batch]
# Progress: ~/vla/<run_name>.log   Finished marker: ~/vla/<run_name>.done (contains the exit status)
RUN=${1:?run name}
STEPS=${2:-24000}
BATCH=${3:-16}
LAB="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
LOG=~/vla/$RUN.log
DONE=~/vla/$RUN.done
rm -f "$DONE"

{
  echo "[$(date '+%F %T')] OVERNIGHT start: $RUN steps=$STEPS batch=$BATCH"
  bash "$LAB/finetune_libero.sh" "$RUN" "$STEPS" "$BATCH" --save_freq=4000 --log_freq=100
  TRAIN_RC=$?
  echo "[$(date '+%F %T')] TRAIN exit=$TRAIN_RC"

  EVAL_RC=skipped
  if [ $TRAIN_RC -eq 0 ]; then
    bash "$LAB/eval_libero.sh" libero_object "" 3 ~/vla/train/"$RUN"/checkpoints/last/pretrained_model \
      --policy.n_action_steps=1
    EVAL_RC=$?
  fi
  echo "[$(date '+%F %T')] EVAL exit=$EVAL_RC"
  echo "train=$TRAIN_RC eval=$EVAL_RC" > "$DONE"
  echo "[$(date '+%F %T')] OVERNIGHT_DONE"
} >> "$LOG" 2>&1
