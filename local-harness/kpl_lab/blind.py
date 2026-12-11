import json
import sys
from pathlib import Path
from local_harness import Registry
from kpl_lab.judge import rate

w = Path(__file__).resolve().parents[2]
c = json.loads((w/'_work/grading/cards.json').read_text(encoding='utf-8-sig'))[sys.argv[2]]['film_opportunities'][sys.argv[3]]
if c:
    r = Registry()
    r.add_tool('rate', 'Blind review', {'type': 'object'}, rate)
    print(r.invoke('rate', dict(model=f'qwen3-vl:{sys.argv[1]}b-instruct-q4_K_M', criteria=c, frames=sys.argv[5:], log_dir=sys.argv[4])))
