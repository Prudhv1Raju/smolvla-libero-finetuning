#!/usr/bin/env bash
# Freeze / unfreeze running LeRobot training or eval jobs in place (SIGSTOP / SIGCONT).
# A frozen job uses no CPU/GPU compute but keeps its exact state (including GPU memory) and continues
# exactly where it stopped. The wrapper scripts (overnight.sh, continue_libero.sh, ...) just wait meanwhile.
#   bash vla_lab/pause_resume.sh pause | resume | status
# From Windows PowerShell:
#   wsl -d Ubuntu-24.04 -- bash /mnt/c/path/to/vla_lab/pause_resume.sh pause
# Avoid sleeping/hibernating the laptop while a job is frozen: GPU (CUDA) state in WSL may not survive it.
PATTERN='lerobot-(train|eval)'
pids=$(pgrep -f "$PATTERN")
if [ -z "$pids" ]; then echo "no lerobot-train / lerobot-eval process running"; exit 0; fi
# Include child processes (e.g. dataloader workers) of each job.
all=$(for p in $pids; do echo "$p"; pgrep -P "$p"; done | sort -u)

case "${1:-status}" in
  pause)  kill -STOP $all && echo "paused: $(echo $all)";;
  resume) kill -CONT $all && echo "resumed: $(echo $all)";;
  status) ;;
  *) echo "usage: $0 pause|resume|status"; exit 1;;
esac
ps -o pid,stat,pcpu,etime,args -p "$(echo $all | tr ' ' ',')" | cut -c1-120
echo "(STAT 'T' = paused, 'R'/'S' = running)"
