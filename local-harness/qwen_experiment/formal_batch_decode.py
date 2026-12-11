import sys
import subprocess
from pathlib import Path
from kpl_lab.score_times import times

def qa_movie(movie):
    output_dir = Path(movie.parent) / 'score_qa'
    output_dir.mkdir(exist_ok=True)
    real_times = times(movie.parent.name)
    cmd = ['python', '-X', 'utf8', '-m', 'kpl_lab.qa_one', str(movie), str(output_dir)] + [str(t) for t in real_times]
    subprocess.run(cmd, check=True)

if len(sys.argv) < 2:
    print("Usage: python formal_batch_decode.py <root_directory>")
    sys.exit(1)

root_dir = Path(sys.argv[1])
for movie_path in root_dir.rglob("*/*/*/*.mp4"):
    if movie_path.name == "movie.mp4":
        score_qa_dir = movie_path.parent / "score_qa"
        if not (score_qa_dir / "qa.json").exists():
            qa_movie(movie_path)
