"""Collect every SmolVLA LIBERO-Object result into one JSON for the report.

Run inside the WSL lerobot env:
    python vla_lab/report/collect_results.py > vla_lab/report/results.json

Success per episode = the episode video is shorter than the 280-step limit (LIBERO ends an episode as
soon as the goal predicate holds). Where an eval's videos were lost (the interrupted 20k run, tasks 1-6),
per-task counts come from the eval progress lines in its log.
"""

import glob
import json
import re
import sys
from pathlib import Path

import av

OUT = Path(__file__).resolve().parents[1] / "outputs" / "smolvla"
HOME = Path.home() / "vla"
MAX_STEPS = 280
TASKS = ["alphabet soup", "cream cheese", "salad dressing", "bbq sauce", "ketchup",
         "tomato sauce", "butter", "milk", "chocolate pudding", "orange juice"]


def video_lengths(run_dir: Path, task: int) -> list[int]:
    vids = sorted(glob.glob(f"{run_dir}/videos/libero_object_{task}/eval_episode_*.mp4"))
    return [sum(1 for _ in av.open(v).decode(video=0)) for v in vids]


def run_from_videos(run_dir: Path, tasks=range(10)) -> dict:
    out = {}
    for t in tasks:
        lens = video_lengths(run_dir, t)
        if lens:
            out[t] = {"success": [n < MAX_STEPS for n in lens], "steps": lens}
    return out


def counts_from_log(log: Path, n_tasks: int) -> list[int]:
    """Per-task success counts from 'Stepping through eval batches: 100% ... 3/3' lines (first of each pair)."""
    text = log.read_text(errors="ignore").replace("\r", "\n")
    lines = [l for l in text.split("\n") if re.search(r"Stepping through eval batches: +100%.*\| 3/3 \[", l)]
    firsts = lines[0::2][:n_tasks]
    return [round(3 * float(re.search(r"running_success_rate=([\d.]+)%", l)[1]) / 100) for l in firsts]


def loss_curve(log: Path) -> list[list[float]]:
    """[step, loss, lr] every log_freq=100 steps. Steps >= 1000 print rounded ('1K'), so number by order."""
    text = log.read_text(errors="ignore").replace("\r", "\n")
    rows = re.findall(r" step:[\d.]+K? .*?loss:([\d.]+) .*?lr:([\d.e-]+)", text)
    return [[100 * (i + 1), float(l), float(lr)] for i, (l, lr) in enumerate(rows)]


def latest(pattern: str) -> Path:
    hits = sorted(OUT.glob(pattern))
    if not hits:
        raise FileNotFoundError(pattern)
    return hits[-1]


models = {}

models["official"] = {"label": "Official checkpoint", "total_steps": None,
                      "tasks": run_from_videos(OUT / "libero_object_20261019_182831")}
models["ovn24k"] = {"label": "Our fine-tune (24k)", "total_steps": 24000,
                    "tasks": run_from_videos(OUT / "ft_ovn24k_libero_object_20261020_041414")}

for step in ("005000", "010000", "015000"):
    try:
        d = latest(f"ft_cont20k_{step}_libero_object_*")
    except FileNotFoundError:
        continue
    tasks = run_from_videos(d)
    if len(tasks) == 10:
        models[f"cont{int(step)//1000}k"] = {"label": f"Continued +{int(step)//1000}k",
                                             "total_steps": 24000 + int(step), "tasks": tasks}

# 20k: tasks 1-6 from the interrupted run's log (videos never written), tasks 7-10 from the resumed run.
first6 = counts_from_log(HOME / "cont20k.log", 6)
rest = run_from_videos(latest("ft_cont20k_020000_libero_object_20261023_*"), tasks=range(6, 10))
tasks20 = {t: {"success": [True] * c + [False] * (3 - c), "steps": None} for t, c in enumerate(first6)}
tasks20.update(rest)
models["cont20k"] = {"label": "Continued +20k", "total_steps": 44000, "tasks": tasks20,
                     "note": "tasks 1-6 from the interrupted 2026-10-20 run (counts only), tasks 7-10 re-run 2026-10-23"}

for m in models.values():
    succ = [s for t in m["tasks"].values() for s in t["success"]]
    m["n_success"], m["n_episodes"] = sum(succ), len(succ)
    m["tasks"] = {str(k): v for k, v in sorted(m["tasks"].items())}

json.dump({"task_names": TASKS, "max_steps": MAX_STEPS, "models": models,
           "loss": {"ovn24k": loss_curve(HOME / "ovn24k.log"), "cont20k": loss_curve(HOME / "cont20k.log")}},
          sys.stdout, indent=1)
for k, m in models.items():
    print(f"{k:9s} {m['n_success']:2d}/{m['n_episodes']}  per task: "
          f"{[sum(t['success']) for t in m['tasks'].values()]}", file=sys.stderr)
