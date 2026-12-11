from pathlib import Path
from qwen_experiment.gather_marks import gather
from kpl_lab.v_total import v_total

def raw_score(base, ops):
    return v_total(ops, gather(Path(base), ops))
