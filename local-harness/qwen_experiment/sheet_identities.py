import sys
from pathlib import Path
import json
import hashlib

cards = json.loads(Path('_work/grading/cards.json').read_text(encoding='utf-8-sig'))

for config in sys.argv[1:]:
    base = Path('qwen_experiment/runs') / config
    for jpg in base.glob('*/*/*/score_qa/*/V*/sheet/combined.jpg'):
        size, mode, n, _, n2, label, _, _ = jpg.relative_to(base).parts
        film = base / size / mode / n
        if not (film / 'movie.mp4').exists() or not (film / 'score_qa' / 'qa.json').exists():
            continue
        with open(film / 'score_qa' / 'qa.json', 'r', encoding='utf-8-sig') as f:
            qa_data = json.load(f)
        try:
            card = cards[n]['film_opportunities'][label]
        except (KeyError, IndexError):
            continue
        sha256 = hashlib.sha256(open(jpg, 'rb').read()).hexdigest()
        group_size = len(card.get('opportunity_points', []))
        sheet = json.dumps(card, ensure_ascii=False)
        print(f"{config}\t{size}\t{mode}\t{n}\t{label}\t{sha256}\t{group_size}\t{sheet}")
