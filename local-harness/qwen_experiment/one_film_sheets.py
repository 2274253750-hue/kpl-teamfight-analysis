from pathlib import Path
from qwen_experiment.film_item import generate_anonymous_review_image

def sheets(base, labels):
    base_path = Path(base)
    reviews = []
    for label in labels:
        review = generate_anonymous_review_image(base, base_path.name, label)
        reviews.append(review)
    return reviews
