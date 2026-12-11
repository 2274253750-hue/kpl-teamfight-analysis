import sys
from qwen_experiment.item_at import item_at
import json

cards = json.load(open("../_work/grading/cards.json"))

for size in ['4', '8']:
    for mode in ['auto', 'guided']:
        for n in ['01', '02', '03', '07', '08', '09']:
            for label in ['V1', 'V2', 'V3', 'V4', 'V5', 'V6', 'V7']:
                count = len(cards[n]['film_opportunities'][label])
                result = item_at(sys.argv[1], sys.argv[2], size, mode, n, label, count)
                print(f"{size}\t{mode}\t{n}\t{label}\t{count}\t{json.dumps(result)}")
