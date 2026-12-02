#!/usr/bin/env bash
# Evaluate a SmolVLA checkpoint on LIBERO with LeRobot.
#   bash vla_lab/smolvla/eval_libero.sh [suite] [task_ids] [episodes_per_task] [policy] [extra lerobot-eval args...]
#   suite:  libero_spatial | libero_object | libero_goal | libero_10
#   policy: Hub id (default: official HuggingFaceVLA/smolvla_libero) or a local checkpoint dir,
#           e.g. ~/vla/train/<run>/checkpoints/last/pretrained_model
#   e.g.  bash vla_lab/smolvla/eval_libero.sh libero_object "[0]" 2     # quick smoke test
#         bash vla_lab/smolvla/eval_libero.sh libero_object "" 3        # all 10 tasks
#   SEED=2000 bash ...   evaluates with another seed (default 1000; the output folder name records it)
set -eo pipefail
source "$(dirname "$0")/../env.sh" lerobot

SEED=${SEED:-1000}
SUITE=${1:-libero_object}
TASK_IDS=${2-"[0]"}  # "" = all tasks in the suite (only an omitted argument means task 0)
EPISODES=${3:-2}
POLICY=${4:-HuggingFaceVLA/smolvla_libero}
shift 4 2>/dev/null || shift $#
# Local checkpoint .../<run>/checkpoints/<step>/pretrained_model -> tag ft_<run>_<step>
if [[ "$POLICY" == */* && -d "$POLICY" ]]; then
  TAG="ft_$(basename "$(dirname "$(dirname "$(dirname "$POLICY")")")")_$(basename "$(dirname "$POLICY")")"
else
  TAG=official
fi
[ "$SEED" != 1000 ] && TAG="${TAG}_seed${SEED}"
OUT="$VLA_LAB/outputs/smolvla/${TAG}_${SUITE}_$(date +%Y%m%d_%H%M%S)"

ARGS=(
  --policy.path="$POLICY"
  --policy.device=cuda
  --env.type=libero
  --env.task="$SUITE"
  --eval.n_episodes="$EPISODES"
  --eval.batch_size=1
  --output_dir="$OUT"
  --seed="$SEED"
)
[ -n "$TASK_IDS" ] && ARGS+=(--env.task_ids="$TASK_IDS")
# Our fine-tunes keep smolvla_base's camera names; map LIBERO's cameras onto them.
if [ "$TAG" != official ]; then
  ARGS+=(--rename_map='{"observation.images.image": "observation.images.camera1", "observation.images.image2": "observation.images.camera2"}')
fi

echo "[$(date +%T)] SmolVLA ($TAG: $POLICY) on $SUITE tasks=${TASK_IDS:-all} episodes/task=$EPISODES seed=$SEED -> $OUT"
lerobot-eval "${ARGS[@]}" "$@"
echo "[$(date +%T)] EVAL_DONE -> $OUT"
