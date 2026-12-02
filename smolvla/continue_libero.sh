#!/usr/bin/env bash
# Continue fine-tuning an earlier SmolVLA run on LIBERO, with overfitting safeguards, then evaluate several
# checkpoints so the best one can be picked (early stopping by simulated success rate).
#   bash vla_lab/smolvla/continue_libero.sh <run_name> <init_checkpoint_dir> [steps] [batch]
# Progress: ~/vla/<run_name>.log   Finished marker: ~/vla/<run_name>.done
#
# Safeguards:
#   - fresh, gentler LR schedule (5e-5 peak, 500 warmup, cosine to 2.5e-6) instead of resuming the old one
#   - image augmentation (LeRobot defaults: colour/sharpness jitter + small affine)
#   - checkpoints every STEPS/4; each one is evaluated in LIBERO afterwards, so a rise-then-fall in success
#     (overfitting) is visible and the best checkpoint can be kept. Picking the best by these 30 episodes is
#     slightly optimistic: confirm it with another --seed.
#   (No held-out validation loss: LeRobot's --dataset.eval_split needs a per-episode 'tasks' column that
#    lerobot/libero lacks, and a continued run has already seen every episode anyway.)
RUN=${1:?run name}
INIT_CKPT=${2:?init checkpoint dir}
STEPS=${3:-20000}
BATCH=${4:-16}
LAB="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
LOG=~/vla/$RUN.log
DONE=~/vla/$RUN.done
rm -f "$DONE"

{
  echo "[$(date '+%F %T')] CONTINUE start: $RUN from $INIT_CKPT steps=$STEPS batch=$BATCH"
  INIT="$INIT_CKPT" bash "$LAB/finetune_libero.sh" "$RUN" "$STEPS" "$BATCH" \
    --save_freq=$((STEPS / 4)) --log_freq=100 \
    --policy.optimizer_lr=5e-5 \
    --policy.scheduler_warmup_steps=500 \
    --policy.scheduler_decay_steps="$STEPS" \
    --policy.scheduler_decay_lr=2.5e-6 \
    --dataset.image_transforms.enable=true
  TRAIN_RC=$?
  echo "[$(date '+%F %T')] TRAIN exit=$TRAIN_RC"

  EVALS=""
  if [ $TRAIN_RC -eq 0 ]; then
    # final first (most likely to be kept), then the earlier quarters
    for STEP in $(printf "%06d" "$STEPS") $(printf "%06d" $((STEPS / 2))) $(printf "%06d" $((STEPS * 3 / 4))) $(printf "%06d" $((STEPS / 4))); do
      CK=~/vla/train/"$RUN"/checkpoints/$STEP/pretrained_model
      [ -d "$CK" ] || { echo "[$(date '+%F %T')] no checkpoint $STEP"; continue; }
      echo "[$(date '+%F %T')] EVAL checkpoint $STEP"
      bash "$LAB/eval_libero.sh" libero_object "" 3 "$CK" --policy.n_action_steps=1
      EVALS="$EVALS $STEP:$?"
    done
  fi
  echo "train=$TRAIN_RC evals=$EVALS" > "$DONE"
  echo "[$(date '+%F %T')] CONTINUE_DONE"
} >> "$LOG" 2>&1
