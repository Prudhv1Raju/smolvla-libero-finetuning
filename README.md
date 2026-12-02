# Fine-tuning SmolVLA on LIBERO with a 6 GB laptop GPU

This project fine-tunes Hugging Face's **SmolVLA** (a 450M-parameter vision-language-action model) from the
robot-pretrained `lerobot/smolvla_base` checkpoint. It evaluates on the **LIBERO-Object** benchmark (MuJoCo,
Franka arm, 10 pick-and-place tasks) and studies how far fine-tuning helps, where it overfits, and how the
model fails. Every run fits on an **RTX A1000 laptop GPU with 6 GB**.

<p align="center">
  <img src="report/gifs/successes.gif" width="960" alt="Fine-tuned SmolVLA completing four LIBERO-Object tasks"><br>
  <em>Our best fine-tune (87%) completing 4 of the 10 LIBERO-Object tasks ("pick up the X and place it in the basket")</em>
</p>

## Results at a glance

| Model | LIBERO-Object success | Episodes |
|---|---|---|
| Official `HuggingFaceVLA/smolvla_libero` | 76.7% | 30 |
| Ours: `smolvla_base` → 24k steps on `lerobot/libero` | 66.7% | 30 |
| Ours: + 10k more steps (lr 5e-5, augmentation) | 93.3% → **87.0%** in the re-test (95% CI 79–92%) | 30 → **100** |
| Ours: + 20k more steps | 66.7% → 76.0% in the re-test | 30 → 100 |
| Ours: + 15k steps on LIBERO-Plus (perturbed demos) | 90.0% | 30 |

Findings:
- **The 30-episode numbers were misleading.** The best checkpoint's 93.3% dropped to 87% when re-tested with a
  new seed and 100 episodes, and the gap to the over-trained checkpoint shrank from 27 to 11 points. All
  comparisons report Fisher's exact test or 95% confidence intervals.
- **More steps on the same 1,693 demos stop paying off** after ~34k total steps: training loss keeps falling
  while success falls back.
- **The official and fine-tuned models fail on different objects, not just more often.** Two failure modes
  repeat: *phantom carry* (the grasp misses but the arm carries an empty gripper to the basket) and
  *dithering* (it hovers over the object and never commits to the grasp).
- **LIBERO-Plus fine-tuning didn't lower standard success** (90%). Its intended gain, robustness to
  perturbations, needs the LIBERO-Plus benchmark to measure.

<p align="center">
  <img src="report/gifs/failure.gif" width="320" alt="A failed episode"><br>
  <em>A failure on the weakest task (tomato sauce, 7/10)</em>
</p>

Also in this repo:
- [`report/smolvla_libero_report.html`](report/smolvla_libero_report.html): a full report with per-task charts and
  episode lengths. Download it and open it in a browser.
- [`docs/VLA_Architectures_Explained.pdf`](docs/VLA_Architectures_Explained.pdf): a field guide to VLA
  architectures (SmolVLA, Octo, π0, OpenVLA, GR00T).
- `outputs/smolvla/*/eval_info.json`: raw per-episode results for every evaluation. Videos are not included.

## Layout

```
smolvla/      setup, training (overnight.sh, continue_libero.sh, plus_overnight.sh) and eval scripts
report/       collect_results.py -> results.json -> build_report.py -> HTML report; make_gifs.py
docs/         VLA architecture guide (PDF + its generator)
outputs/      eval_info.json for every evaluation, loss curve
env.sh        venv + LIBERO config; pause_resume.sh / keep_awake.ps1 for long runs on a laptop
```

## Setup (once)

Runs in WSL Ubuntu-24.04 (any Linux with an NVIDIA GPU should work); the venv goes to `~/vla/envs/lerobot`
(LeRobot 0.6.1, MuJoCo 3.8.1).

```bash
bash smolvla/setup_lerobot.sh
```

Gotchas this handles (see comments in the scripts):
- PyPI's CDN is randomly slow on this network; torch + CUDA come from download.pytorch.org and the
  rest installs in retried 4-minute attempts.
- WSL has no working EGL, so rendering goes through WSLg with GLFW (`MUJOCO_GL=glx` makes robosuite
  use its GLFW context). Rendering uses the CPU or the Intel iGPU, leaving the NVIDIA GPU to the model.
- LIBERO asks interactive questions on first import; `env.sh` writes `~/.libero/config.yaml` first.

## Run

```bash
# suite: libero_spatial | libero_object | libero_goal | libero_10 ; task_ids "" = all tasks
bash smolvla/eval_libero.sh libero_object "" 3
```

Results land in `outputs/<model>/<suite>_<timestamp>/` (`eval_info.json` + one video per episode).

## Experiment log

### SmolVLA (`HuggingFaceVLA/smolvla_libero`), LIBERO-Object, 2026-10-19

Settings: checkpoint defaults (`n_action_steps=1`, 10 flow-matching steps), seed 1000, 3 episodes/task,
hard resets. RTX A1000 6 GB, ~1.8 control steps/s, 58 min for 30 episodes.

**76.7% (23/30)**. The official protocol is 10 episodes/task over 3 seeds, so treat this as ±8%.

| Task | Instruction | Success | Steps (280 = timeout) |
|---|---|---|---|
| 1 | alphabet soup | 3/3 | 167, 117, 148 |
| 2 | cream cheese | 1/3 | 136, 280, 280 |
| 3 | salad dressing | 3/3 | 115, 128, 111 |
| 4 | bbq sauce | 3/3 | 142, 129, 136 |
| 5 | ketchup | 2/3 | 150, 156, 280 |
| 6 | tomato sauce | 3/3 | 149, 160, 134 |
| 7 | butter | 3/3 | 163, 161, 153 |
| 8 | milk | 1/3 | 280, 280, 151 |
| 9 | chocolate pudding | 2/3 | 162, 166, 280 |
| 10 | orange juice | 2/3 | 132, 120, 280 |

Failure modes seen in the videos:
- **Phantom carry**: the grasp misses, but the policy continues the learned motion and carries an
  empty gripper to the basket (milk, and the first smoke test). No check of whether the grasp worked.
- **Dithering**: hovers over the target, never committing to grasp-and-lift (cream cheese).

References for comparison: SmolVLA paper ~87% average over the 4 suites (per-suite not confirmed);
an independent reproduction reported 70.8% on Object; pi0.5 reaches 99% on Object (LeRobot docs).

### Our own fine-tune (`ovn24k`), LIBERO-Object, 2026-10-20

Start: `lerobot/smolvla_base` (robot-pretrained, never saw LIBERO). Data: `lerobot/libero`, all 40 tasks
(1,693 human demos, 273k frames). 24,000 steps x batch 16 = 384k samples (~1.4 epochs), lr 1e-4 peak with
1k-step warmup and cosine decay; frozen VLM, 100M trainable params; 8 h 11 min on the RTX A1000 (4.8 GB
peak). Cameras renamed image->camera1, image2->camera2. Eval exactly as above, with `n_action_steps=1`.

```bash
bash smolvla/overnight.sh <run_name> 24000 16     # train + auto-eval; ~9 h
```

Loss: 2.32 (step 100) -> 0.69 (1k) -> 0.49 (4k) -> 0.41 (12k) -> 0.38 (24k); plot in
`outputs/smolvla/ovn24k_loss.png`. Checkpoints every 4k steps in `~/vla/train/ovn24k/checkpoints/`.

**66.7% (20/30)** vs 76.7% (23/30) for the official checkpoint. A 3-episode gap at n=30 is within noise.

| Task | Official | Ours |
|---|---|---|
| alphabet soup | 3/3 | 3/3 |
| cream cheese | 1/3 | **3/3** |
| salad dressing | 3/3 | **0/3** |
| bbq sauce | 3/3 | 1/3 |
| ketchup | 2/3 | 2/3 |
| tomato sauce | 3/3 | 2/3 |
| butter | 3/3 | 2/3 |
| milk | 1/3 | 2/3 |
| chocolate pudding | 2/3 | 3/3 |
| orange juice | 2/3 | 2/3 |

Salad dressing (tall narrow bottle): the official model grips it by the neck; ours never secures it
(phantom carry / hovering). The two models fail on different objects, not just more often.

### Continued fine-tune (`cont20k`), LIBERO-Object, 2026-10-20 → 23

Started from `ovn24k` (24k steps): 20,000 more steps x batch 16, fresh schedule with lr 5e-5 peak, 500-step
warmup and cosine decay, image augmentation on, a checkpoint every 5k. Every checkpoint was evaluated with the
same protocol as above.

```bash
bash smolvla/continue_libero.sh <run_name> <init_checkpoint_dir> 20000 16
bash pause_resume.sh pause|resume|status     # freeze/unfreeze a running job
```

| Total steps | Checkpoint | Success |
|---|---|---|
| 24k | ovn24k | 66.7% (20/30) |
| 29k | +5k | 66.7% (20/30) |
| **34k** | **+10k** | **93.3% (28/30)** |
| 39k | +15k | 70.0% (21/30) |
| 44k | +20k | 66.7% (20/30) * |
| — | official | 76.7% (23/30) |

\* +20k: tasks 1-6 come from the run interrupted by a shutdown (counts only), tasks 7-10 were re-run 2 days later.

Fisher's exact test: +10k vs its pooled neighbours (61/90) p = 0.007 (~0.035 after picking the best of 5);
vs ovn24k p = 0.02; **vs official p = 0.15, so not significant**. Only one checkpoint improved, and loss kept
falling slowly while success fell back, so more steps on the same 1,693 demos stopped paying off.
**Next:** re-test +10k with a different seed before building on it, then add more varied demos (LIBERO-Plus).

Full report with charts: `report/smolvla_libero_report.html` (rebuild: `collect_results.py` in WSL →
`build_report.py`).

Laptop note: sustained load throttles this laptop (GPU drops to P5 at 20 W, CPU to ~19% speed); a restart
cleared the CPU throttle. LIBERO renders on the CPU here, so CPU throttling slows evals the most.

### Re-test with a new seed (overfitting check), 2026-11-02

`smolvla/retest_seed2000.sh`: seed 2000, **10 episodes per task (100 per checkpoint)**, otherwise the same
protocol (`SEED=2000 bash eval_libero.sh libero_object "" 10 <ckpt> --policy.n_action_steps=1`).

| Checkpoint | Seed 1000, n=30 | **Seed 2000, n=100** | 95% CI | Per task (seed 2000) |
|---|---|---|---|---|
| cont20k +10k | 93.3% | **87.0%** | 79–92% | 9,9,9,10,8,7,10,8,9,8 |
| cont20k +20k | 66.7% | **76.0%** | 67–83% | 10,7,7,6,7,10,8,8,6,7 |

+10k beats +20k by 11 points and wins on 7 of 10 tasks (Fisher one-sided p = 0.034, two-sided p = 0.068).
Training past +10k mildly hurts (overfitting to the 1,693 demos), but much less than the n=30 tests suggested
(27 points). Keep the +10k checkpoint (~34k total steps); improve further with more data, not more steps.
+10k vs official (76.7%, n=30): p = 0.25, so not yet established.

### LIBERO-Plus fine-tune (`plus15k`), LIBERO-Object, 2026-10-24 → 31

Started from cont20k +10k (93.3%): 15,000 steps x batch 16 on `lerobot/libero_plus` (14,347 demos, same 40 tasks
under camera/lighting/layout perturbations; same episode lengths and action scale as lerobot/libero), lr 5e-5,
augmentation on, cameras front/wrist -> camera1/camera2. Script: `smolvla/plus_overnight.sh`.

| Checkpoint | LIBERO-Object | Per task |
|---|---|---|
| +5k | 90.0% (27/30) | 3,3,3,3,3,3,2,3,3,1 |
| +10k | 76.7% (23/30) | 2,2,3,3,2,2,3,2,2,2 |
| +15k | 90.0% (27/30) | 3,3,3,3,3,3,2,2,3,2 |

No gain over the 93.3% starting point on standard LIBERO-Object; the 76.7-93.3% spread is within the noise of
30 episodes. What LIBERO-Plus should improve is robustness to perturbations, which this test does not measure:
evaluate on the LIBERO-Plus benchmark (`--env.type=libero_plus`) to check that.

### Where SmolVLA stands (2026-11-03, parked)

Best: cont20k +10k, 87% on LIBERO-Object (n=100). For comparison on Object: OpenVLA 7B 88.4%, Octo 85.7%,
SmolVLA re-tested by the SMILE paper (arXiv 2608.29432) 91.4%, π0 98.8%, OpenVLA-OFT 98.4%. Only the Object
suite has been tested. The model was trained on all 40 tasks, so Spatial, Goal and Long (LIBERO-10) can be
evaluated without retraining.

Architecture tweaks to try next. Fair protocol: start from ovn24k, 10k steps with the cont20k recipe, one change
at a time, then seed 2000 with n=100, compared against 87%.
- **A. `--policy.chunk_size=16`** (default 50). Our trained weights still load: no weights depend on chunk length,
  since action positions use rotary position encoding (RoPE). OpenVLA-OFT uses chunk 8 on LIBERO. Recommended first.
- **B. LoRA inside the frozen VLM.** LeRobot 0.6.1 supports `--peft.*`, but `peft` isn't installed. SmolVLA's
  default LoRA targets cover only the action expert, so custom `target_modules` are needed for the VLM's
  attention. Expect slower training and more VRAM.
- **C. `--policy.num_expert_layers=8`** (expert 98M → ~49M parameters). The expert's layers no longer line up
  with the VLM layers, so this needs retraining from `smolvla_base`.
- Inference-only options: `--policy.num_steps` 10 → 4, and `--policy.n_action_steps` 5/10.

Other ideas: LIBERO-Plus benchmark eval for plus15k, self-generated (filtered) demos.
