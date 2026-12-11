from kpl_lab.count_format import fmt
import kpl_lab.judge_vision
def redo(size, n, label, jpg, dest):
    import json
    from pathlib import Path
    from kpl_lab.judge import rate
    from kpl_lab.rating_schema import FORMAT
    import sys

    w = Path(__file__).resolve().parents[2]
    c = json.loads((w/'_work/grading/cards.json').read_text(encoding='utf-8-sig'))[sys.argv[2]]['film_opportunities'][label]
    if not c: return
    kpl_lab.judge_vision.FORMAT = fmt(len(c))
    rate(f'qwen3-vl:{size}b-instruct-q4_K_M', c, [str(jpg)], str(dest))
