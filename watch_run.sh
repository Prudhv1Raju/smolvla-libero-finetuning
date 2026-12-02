#!/usr/bin/env bash
# Emit one line per event for a training/eval run log: GPU power-state changes, every 1k steps,
# checkpoint evals and their results, errors. Reads only the end of the log to stay light on CPU.
#   bash vla_lab/watch_run.sh <run_name> <total_steps> [poll_seconds]
RUN=${1:?run name}
TOTAL=${2:?total steps}
POLL=${3:-120}
LOG=~/vla/$RUN.log
prev_state=""
last_k=""
last_event=""
while true; do
  gpu=$(nvidia-smi --query-gpu=pstate,clocks.mem,enforced.power.limit --format=csv,noheader 2>/dev/null)
  state=${gpu%%,*}
  tailtxt=$(tail -c 65536 "$LOG" | tr '\r' '\n')
  bar=$(grep -E "^Training: " <<< "$tailtxt" | tail -1)
  step=$(grep -oE "\| [0-9]+/$TOTAL" <<< "$bar" | grep -oE "[0-9]+/" | tr -d /)
  rate=$(grep -oE "[0-9.]+s/step|[0-9.]+step/s" <<< "$bar")
  left=$(grep -oE "<[0-9:]+" <<< "$bar" | tr -d '<')

  if [ "$state" != "$prev_state" ]; then
    echo "GPU state: $gpu | step ${step:-?}/$TOTAL at ${rate:-?}"
    prev_state=$state
  fi
  k=$(( ${step:-0} / 1000 ))
  if [ -n "$last_k" ] && [ "$k" != "$last_k" ]; then
    echo "step $step/$TOTAL at $rate, ~$left left"
  fi
  last_k=$k

  # Newest run-level event (train exit, eval start/result, errors) if it changed since the last poll
  ev=$(grep -E "DOWNLOAD (attempt|exit)|DOWNLOAD_OK|WAITING_FOR_AC|on AC power|TRAIN exit|EVAL checkpoint|'pc_success': [0-9.]+, 'n_episodes': 30, 'eval_s'|CONTINUE_DONE|OVERNIGHT_DONE|PLUS_DONE|Traceback|out of memory" <<< "$tailtxt" | tail -1)
  if [ -n "$ev" ] && [ "$ev" != "$last_event" ]; then
    sed -E "s/.*'pc_success': ([0-9.]+), 'n_episodes': 30.*/EVAL RESULT: pc_success=\1%/" <<< "$ev" | cut -c1-200
    last_event=$ev
  fi
  sleep "$POLL"
done
