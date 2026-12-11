import subprocess
from pathlib import Path
from kpl_lab.score_times import times

def qa_movie(movie):
    output_dir = Path(movie.parent) / 'score_qa'
    output_dir.mkdir(exist_ok=True)
    real_times = times(movie.parent.name)
    cmd = ['python', '-X', 'utf8', '-m', 'kpl_lab.qa_one', str(movie), str(output_dir)] + [str(t) for t in real_times]
    subprocess.run(cmd, check=True)
