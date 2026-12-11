import sys
from pathlib import Path
from collections import Counter
from qwen_experiment.sheet_identity import identity

base = Path('qwen_experiment/runs') / sys.argv[1]
cards = Path('../_work/grading/cards.json').read_text().strip('{}').replace(' ', '').replace('\n', '').replace('"', '').split(',') if Path('../_work/grading/cards.json').exists() else {}

cards = {k.strip(): v.strip() for k, v in [x.split(':', 1) for x in cards]}
cards = {k: v for k, v in cards.items() if k and v}  # clean

ops = {}
for card in cards:
    if 'film_opportunities' not in cards[card]:
        continue
    for label, opportunities in cards[card]['film_opportunities'].items():
        if opportunities and isinstance(opportunities, str):
            if opportunities.strip() and not opportunities.strip().startswith('['):
                opportunities = opportunities.strip()
            elif opportunities.strip().startswith('['):
                opportunities = opportunities.strip()
            else:
                continue
            ops[card] = opportunities
        elif isinstance(opportunities, list):
            ops[card] = opportunities

counter = Counter()

for jpg in base.glob('*/*/*/score_qa/*/V*/sheet/combined.jpg'):
    size, mode, n, _, n2, label, _, _ = jpg.relative_to(base).parts
    mp4_path = base / size / mode / n / 'movie.mp4'
    qa_path = base / size / mode / n / 'score_qa' / 'qa.json'
    if not (mp4_path.exists() and qa_path.exists()):
        continue
    card = str(n)
    if card not in cards:
        continue
    if label not in cards[card].get('film_opportunities', {}):
        continue
    if cards[card].get('film_opportunities', {}).get(label, '') == '':  # empty
        continue
    if n != n2:
        continue
    try:
        key, value = identity(jpg, n, label, ops)
        counter[key] += 1
    except Exception as e:
        pass

print(f"Total images: {sum(counter.values())}, Unique keys: {len(counter)}, Difference: {sum(counter.values()) - len(counter)}")
