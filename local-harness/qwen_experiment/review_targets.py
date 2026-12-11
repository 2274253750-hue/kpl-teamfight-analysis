# 旧代码（问题所在）：
import qwen_experiment
import kpl_lab

# 新代码（修复后）：
from qwen_experiment.economic_times import economic_seconds
from kpl_lab.targets import wanted

def targets_for_review(case, card, label):
    if label == "V1":
        return economic_seconds(card)
    else:
        return wanted(case, card, label)
