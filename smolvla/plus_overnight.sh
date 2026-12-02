#!/usr/bin/env bash
# Overnight: fine-tune the best SmolVLA checkpoint (cont20k +10k, 93.3% on LIBERO-Object) on LIBERO-Plus
# (same 40 tasks, 14,347 new demos under camera / lighting / layout perturbations), then evaluate.
#   bash vla_lab/smolvla/plus_overnight.sh <run_name> [steps] [batch]
# Progress: ~/vla/<run_name>.log   Finished marker: ~/vla/<run_name>.done
#
# Checked beforehand (2026-10-24): LIBERO-Plus and lerobot/libero share all 40 task strings, the same episode
# lengths (median 138 vs 140 frames) and the same action scale, so their different 'fps' labels are metadata
# only. Cameras front/wrist are mapped to camera1/camera2 by finetune_libero.sh.
RUN=${1:?run name}
STEPS=${2:-15000}
BATCH=${3:-16}
INIT_CKPT=~/vla/train/cont20k/checkpoints/010000/pretrained_model
LAB="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
LOG=~/vla/$RUN.log
DONE=~/vla/$RUN.done
rm -f "$DONE"

{
  echo "[$(date '+%F %T')] PLUS start: $RUN from $INIT_CKPT steps=$STEPS batch=$BATCH"
  source ~/vla/envs/lerobot/bin/activate

  # 1. Download (resumable; retried because large Hub downloads on this network can stall)
  DL_RC=1
  for attempt in $(seq 1 12); do
    echo "[$(date '+%F %T')] DOWNLOAD attempt $attempt"
    # LeRobot's own loader, so files land in its cache (~/.cache/huggingface/lerobot) where training looks
    timeout 3600 python -c "
from lerobot.datasets.lerobot_dataset import LeRobotDataset
ds = LeRobotDataset('lerobot/libero_plus', video_backend='pyav')
print('DOWNLOAD_OK', ds.root, ds.num_episodes, 'episodes', ds.num_frames, 'frames')" && { DL_RC=0; break; }
    sleep 30
  done
  echo "[$(date '+%F %T')] DOWNLOAD exit=$DL_RC size=$(du -sh ~/.cache/huggingface/lerobot/hub/datasets--lerobot--libero_plus 2>/dev/null | cut -f1)"
  [ $DL_RC -eq 0 ] || { echo "train=skipped download=failed" > "$DONE"; echo "[$(date '+%F %T')] PLUS_DONE"; exit 1; }

  # Training on battery would drain it mid-run: wait (up to 6 h) until Windows reports AC power.
  # Win32_Battery.BatteryStatus 1 = discharging (on battery); anything else = on AC / charging.
  on_battery() { [ "$(powershell.exe -NoProfile -Command '(Get-CimInstance Win32_Battery).BatteryStatus' 2>/dev/null | tr -d '\r ')" = "1" ]; }
  waited=0
  while on_battery && [ $waited -lt 360 ]; do
    [ $((waited % 15)) -eq 0 ] && echo "[$(date '+%F %T')] WAITING_FOR_AC (on battery, ${waited} min so far)"
    sleep 60; waited=$((waited + 1))
  done
  on_battery && { echo "download=$DL_RC train=skipped reason=on_battery" > "$DONE"; echo "[$(date '+%F %T')] PLUS_DONE"; exit 1; }
  echo "[$(date '+%F %T')] on AC power, starting training"

  # 2. Fine-tune with the same safeguards as the continued run
  DATASET=lerobot/libero_plus INIT="$INIT_CKPT" bash "$LAB/finetune_libero.sh" "$RUN" "$STEPS" "$BATCH" \
    --save_freq=5000 --log_freq=100 \
    --policy.optimizer_lr=5e-5 \
    --policy.scheduler_warmup_steps=500 \
    --policy.scheduler_decay_steps="$STEPS" \
    --policy.scheduler_decay_lr=2.5e-6 \
    --dataset.image_transforms.enable=true
  TRAIN_RC=$?
  echo "[$(date '+%F %T')] TRAIN exit=$TRAIN_RC"

  # 3. Evaluate final and middle checkpoints on standard LIBERO-Object (same protocol as all earlier results)
  EVALS=""
  if [ $TRAIN_RC -eq 0 ]; then
    for STEP in $(printf "%06d" "$STEPS") $(printf "%06d" $((STEPS * 2 / 3))); do
      CK=~/vla/train/"$RUN"/checkpoints/$STEP/pretrained_model
      [ -d "$CK" ] || { echo "[$(date '+%F %T')] no checkpoint $STEP"; continue; }
      echo "[$(date '+%F %T')] EVAL checkpoint $STEP"
      bash "$LAB/eval_libero.sh" libero_object "" 3 "$CK" --policy.n_action_steps=1
      EVALS="$EVALS $STEP:$?"
      echo "[$(date '+%F %T')] EVAL $STEP done"
    done
  fi
  echo "download=$DL_RC train=$TRAIN_RC evals=$EVALS" > "$DONE"
  echo "[$(date '+%F %T')] PLUS_DONE"
} >> "$LOG" 2>&1
