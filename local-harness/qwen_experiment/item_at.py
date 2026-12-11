from pathlib import Path
from qwen_experiment.pair_item_summary import summary_for_pair
from qwen_experiment.read_arm import read_arm

def item_at(a, b, size, mode, n, label, count):
    dir1 = Path("qwen_experiment/runs") / a / size / mode / n / "score_qa" / n / label / "sheet"
    dir2 = Path("qwen_experiment/runs") / b / size / mode / n / "score_qa" / n / label / "sheet"
    
    # 检查双方是否都有成片
    has_arm1, _, _ = read_arm(a, size, mode, n)
    has_arm2, _, _ = read_arm(b, size, mode, n)
    
    if not has_arm1 or not has_arm2:
        return None
    
    return summary_for_pair(dir1, dir2, count)
