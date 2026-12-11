import os
from pathlib import Path
from qwen_experiment.qa_single import qa_movie

def main():
    base = Path('qwen_experiment/runs')
    for movie in base.rglob('movie.mp4'):
        qa_dir = movie.parent / 'score_qa'
        qa_file = qa_dir / 'qa.json'
        if not qa_file.exists():
            try:
                qa_movie(movie)
                print(f"✅ {movie.name} processed")
            except Exception as e:
                print(f"❌ {movie.name} failed: {e}")
        else:
            print(f"⏭️ {movie.name} already processed: {qa_file}")
