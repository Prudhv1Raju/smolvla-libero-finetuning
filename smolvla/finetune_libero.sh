#!/usr/bin/env bash
# Fine-tune SmolVLA from the robot-pretrained base on the LIBERO demonstrations (all 40 tasks).
#   bash vla_lab/smolvla/finetune_libero.sh <run_name> <steps> [batch_size] [extra lerobot-train args...]
#   e.g. bash vla_lab/smolvla/finetune_libero.sh trial 60 8
#
# Checkpoints go to ~/vla/train/<run_name> (Linux filesystem: each checkpoint is ~1 GB and /mnt/c is slow).
# Base config: frozen vision encoder, only the ~100M-parameter action expert (+ state projection) trains.
#
# smolvla_base was pretrained with cameras camera1/2/3; LIBERO has image (scene) + image2 (wrist).
# RENAME maps them onto camera1/camera2 (camera3 stays unused - LeRobot accepts a subset of cameras).
# Evaluate the result with the same map: eval_libero.sh <checkpoint> passes it automatically.
set -eo pipefail
source "$(dirname "$0")/../env.sh" lerobot

INIT=${INIT:-lerobot/smolvla_base}  # starting weights; set INIT=<checkpoint dir> to continue a previous run
DATASET=${DATASET:-lerobot/libero}  # e.g. DATASET=lerobot/libero_plus (cameras front/wrist, see RENAME)
RUN=${1:?run name}
STEPS=${2:?steps}
BATCH=${3:-8}
shift 3 || shift $#
OUT=~/vla/train/$RUN
if [ "$DATASET" = "lerobot/libero_plus" ]; then
  DEFAULT_RENAME='{"observation.images.front": "observation.images.camera1", "observation.images.wrist": "observation.images.camera2"}'
else
  DEFAULT_RENAME='{"observation.images.image": "observation.images.camera1", "observation.images.image2": "observation.images.camera2"}'
fi
RENAME=${RENAME:-$DEFAULT_RENAME}

echo "[$(date +%T)] fine-tune $INIT on $DATASET: steps=$STEPS batch=$BATCH -> $OUT"
lerobot-train \
  --policy.path="$INIT" \
  --policy.push_to_hub=false \
  --policy.device=cuda \
  --dataset.repo_id="$DATASET" \
  --dataset.video_backend=torchcodec \
  --rename_map="$RENAME" \
  --batch_size="$BATCH" \
  --steps="$STEPS" \
  --num_workers=8 \
  --log_freq=10 \
  --save_freq="$STEPS" \
  --output_dir="$OUT" \
  --job_name="smolvla_libero_$RUN" \
  --wandb.enable=false \
  --seed=1000 \
  "$@"
echo "[$(date +%T)] TRAIN_DONE -> $OUT"
