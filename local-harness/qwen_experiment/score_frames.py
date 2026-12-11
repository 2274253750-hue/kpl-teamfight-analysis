import json
from kpl_lab.material import load_case
from qwen_experiment.review_targets import targets_for_review as wanted
from kpl_lab.locate import locate

def paths_for(n, qa_dir, label):
    with open("../_work/grading/cards.json", encoding="utf-8-sig") as f:
        cards = json.load(f)
    card = cards[n]
    case = load_case(n, "auto", "4b")
    wanted_targets = wanted(case, card, label)
    return locate(qa_dir, wanted_targets)
