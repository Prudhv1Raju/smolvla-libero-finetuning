# Shared environment for VLA lab runs inside WSL. Usage: source vla_lab/env.sh <envname>
# (envname = lerobot | openpi | groot ...; each lives in ~/vla/envs/<envname>)

export PATH="$HOME/.local/bin:$PATH"
source ~/vla/envs/"${1:-lerobot}"/bin/activate

# Rendering in WSL: EGL is unavailable, so render through WSLg with GLFW.
# robosuite forces MUJOCO_GL=egl unless it is "osmesa"/"glx"; "glx" makes it fall through to its
# GLFW context. GALLIUM_DRIVER picks the GL device: unset = CPU (llvmpipe), d3d12 = Intel iGPU.
# Either way the NVIDIA GPU stays free for the model.
export MUJOCO_GL=glx
export PYOPENGL_PLATFORM=glx
export GALLIUM_DRIVER="${GALLIUM_DRIVER:-}"

# LIBERO prompts for a dataset path on first import; write its default config up front.
if [ ! -f ~/.libero/config.yaml ]; then
  LIBERO_ROOT=$(python -c "import importlib.util, os; print(os.path.dirname(importlib.util.find_spec('libero').origin) + '/libero')")
  mkdir -p ~/.libero
  cat > ~/.libero/config.yaml <<EOF
benchmark_root: $LIBERO_ROOT
bddl_files: $LIBERO_ROOT/bddl_files
init_states: $LIBERO_ROOT/init_files
datasets: $LIBERO_ROOT/../datasets
assets: $LIBERO_ROOT/assets
EOF
fi

VLA_LAB="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
export VLA_LAB
