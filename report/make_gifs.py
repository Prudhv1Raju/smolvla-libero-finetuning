"""Build README GIFs from an eval run: successes on 4 tasks side by side, plus one failure.

Usage (needs ffmpeg):  python report/make_gifs.py outputs/smolvla/<eval_run_dir>
Writes report/gifs/successes.gif and report/gifs/failure.gif.
"""
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
run = Path(sys.argv[1]).resolve()
info = json.load(open(run / "eval_info.json"))
out = HERE / "gifs"
out.mkdir(exist_ok=True)


def video(task, ep):
    return run / "videos" / f"libero_object_{task}" / f"eval_episode_{ep}.mp4"


def pick(task, success):
    s = info["per_task"][task]["metrics"]["successes"]
    return next(i for i, ok in enumerate(s) if bool(ok) == success)


SCALE = "fps=12,scale=240:-1:flags=lanczos"
PALETTE = "split[a][b];[a]palettegen=max_colors=128[p];[b][p]paletteuse=dither=bayer:bayer_scale=4"

tasks = [0, 3, 6, 9]
ins = sum((["-i", str(video(t, pick(t, True)))] for t in tasks), [])
chains = ";".join(f"[{i}:v]{SCALE},tpad=stop_mode=clone:stop_duration=6[v{i}]" for i in range(len(tasks)))
stack = "".join(f"[v{i}]" for i in range(len(tasks))) + f"hstack=inputs={len(tasks)}:shortest=1,{PALETTE}"
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *ins, "-filter_complex", f"{chains};{stack}",
                "-loop", "0", str(out / "successes.gif")], check=True)

ft = min(range(10), key=lambda t: sum(info["per_task"][t]["metrics"]["successes"]))  # weakest task
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(video(ft, pick(ft, False))),
                "-filter_complex", f"{SCALE.replace('240', '320')},{PALETTE}", "-loop", "0",
                str(out / "failure.gif")], check=True)
print("successes:", [(t, pick(t, True)) for t in tasks], "failure: task", ft, "ep", pick(ft, False))
for f in sorted(out.glob("*.gif")):
    print(f.name, f.stat().st_size // 1024, "KB")
