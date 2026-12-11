import os
from pathlib import Path
from qwen_experiment import submit_verified_png, finish_png, baseline_v1

def run_one(size, mode, n, kind, old_log, png):
    dest = Path("qwen_experiment/runs") / kind / size / mode / str(n)
    dest.mkdir(parents=True, exist_ok=True)
    log_path = dest / "log.json"
    analysis_path = dest / "analysis.json"
    movie_path = dest / "movie.mp4"
    
    if not log_path.exists():
        submit_verified_png.call(old_log, png, str(dest))
    if not analysis_path.exists():
        finish_png.finish(dest)
    if not movie_path.exists():
        baseline_v1.run_render(size, mode, n, kind, [])
