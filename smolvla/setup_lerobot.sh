#!/usr/bin/env bash
# Step 1 of the VLA lab: LeRobot (SmolVLA + LIBERO) in an isolated venv inside WSL.
# Logs: ~/vla/install.log (progress) and ~/vla/install_verbose.log (uv -v details)
#
# PyPI's CDN is randomly slow per connection on this network (fast or ~0.1 MB/s), while
# download.pytorch.org is consistently fast. So: torch + CUDA libs from the PyTorch index, and the
# remaining PyPI packages in short attempts - finished downloads stay in uv's cache and each retry
# opens fresh connections.
set -uo pipefail
export PATH="$HOME/.local/bin:$PATH"
cd ~/vla
source envs/lerobot/bin/activate
LOG=~/vla/install.log
VLOG=~/vla/install_verbose.log
: > "$LOG"; : > "$VLOG"
log() { echo "[$(date +%T)] $*" | tee -a "$LOG"; }

log "stage 1: torch 2.11.0 + torchvision 0.26.0 from download.pytorch.org (cu130)"
if ! uv pip install -v torch==2.11.0 torchvision==0.26.0 \
      --index-url https://download.pytorch.org/whl/cu130 2>>"$VLOG"; then
  log "cu130 build failed, trying cu128"
  uv pip install -v torch==2.11.0 torchvision==0.26.0 \
      --index-url https://download.pytorch.org/whl/cu128 2>>"$VLOG" || { log "STAGE1_FAILED"; exit 1; }
fi
log "stage 1 done: $(python -c 'import torch; print("torch", torch.__version__)')"

log "stage 2: lerobot[smolvla,libero] from PyPI (4 min attempts)"
for attempt in $(seq 1 20); do
  log "stage 2 attempt $attempt"
  timeout 240 uv pip install -v "lerobot[smolvla,libero]" 2>>"$VLOG"
  rc=$?
  if [ $rc -eq 0 ]; then log "stage 2 done"; break; fi
  if [ $rc -ne 124 ]; then log "stage 2 attempt $attempt exited with error $rc"; fi
  [ $attempt -eq 20 ] && { log "STAGE2_FAILED"; exit 1; }
done

log "verify"
python - <<'EOF' 2>&1 | tee -a "$LOG"
import torch, lerobot
print("torch", torch.__version__, "cuda", torch.cuda.is_available(),
      torch.cuda.get_device_name(0) if torch.cuda.is_available() else "")
print("lerobot", lerobot.__version__)
EOF
log "SETUP_DONE"
