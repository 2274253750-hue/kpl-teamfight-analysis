from qwen_experiment.marks_for import marks_for
from kpl_lab.v_total import v_total

def film_score(config, size, mode, n, ops):
    sheet_path = f"runs/{config}/{size}/{mode}/{n}/score_qa/{n}/verified_points/sheet"
    real_marks = marks_for(sheet_path, 7)
    if real_marks is None:
        return [{}], 0, []
    rows, total, pending = v_total(ops, {k: v for k, v in zip(['V1','V2','V3','V4','V5','V6','V7'], real_marks)})
    return [rows], total, pending
