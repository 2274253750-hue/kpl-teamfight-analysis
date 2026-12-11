from pathlib import Path
from qwen_experiment.film_item import generate_anonymous_review_image

def sheets(base, labels):
    base_path = Path(base)
    reviews = []
    for label in labels:
        # 检查是否存在已生成的评分图
        target_path = base_path / 'score_qa' / base_path.name / label / 'sheet' / 'combined.jpg'
        if target_path.exists():
            # 如果存在，直接加入路径字符串
            reviews.append(str(target_path))
        else:
            # 否则调用原函数生成
            review = generate_anonymous_review_image(base, base_path.name, label)
            reviews.append(review)
    return reviews
