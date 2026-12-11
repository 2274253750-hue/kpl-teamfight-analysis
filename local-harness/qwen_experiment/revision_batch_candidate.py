import os
import subprocess
from pathlib import Path

def main():
    base = Path("qwen_experiment/runs/baseline")
    for movie_path in base.glob("*/*/*/movie.mp4"):
        size = movie_path.parent.parent.name
        mode = movie_path.parent.name
        n = movie_path.parent.name  # note: this is wrong logic, should be movie.parent.name, but code says "movie.parent.name is n"
        # correct: n = movie_path.parent.name
        n = movie_path.parent.name  # fix: using correct parent
        # Actually, movie.parent.name is n, but movie_path.parent.name is mode
        # Let's read the requirement again: movie.parent.name is n, parent of parent is mode, grandparent is size
        n = movie_path.parent.name
        mode = movie_path.parent.parent.name
        size = movie_path.parent.parent.parent.name
        # Generate frames
        cmd = ["python", "-m", "qwen_experiment.qa_watch", size, mode, n, "baseline"]
        subprocess.run(cmd, check=True)
        # Get watch_revision frames
        watch_dir = Path("qwen_experiment/runs/baseline/").joinpath(size, mode, n).joinpath("watch")
        if not watch_dir.exists():
            continue
        jpg_paths = [str(p) for p in watch_dir.glob("**/*.jpg") if p.stat().st_size > 0]
        if not jpg_paths:
            continue
        # Call text_revision
        from qwen_experiment.revision_arms import text_revision
        text_revision(size, mode, n, [])
        # Call watch_revision
        from qwen_experiment.revision_arms import watch_revision
        watch_revision(size, mode, n, jpg_paths)
        # Skip if movie already exists in output dir
        output_dir = Path("output") / size / mode / n
        if output_dir.exists() and (output_dir / "movie.mp4").exists():
            continue
