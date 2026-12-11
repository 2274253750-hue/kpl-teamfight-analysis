import json
from kpl_lab.material import load_case
from kpl_lab.targets import wanted
from kpl_lab.locate import locate
from qwen_experiment.score_frames import paths_for
from qwen_experiment.score_pixels import review_pixels

def generate_anonymous_review_image(movie_path, film_id, rating_item):
    qa_dir = f"{movie_path}/score_qa"
    frame_paths = paths_for(film_id, qa_dir, rating_item)
    out_dir = f"{movie_path}/score_qa/{film_id}/{rating_item}"
    result = review_pixels(frame_paths, rating_item, out_dir)
    return result
