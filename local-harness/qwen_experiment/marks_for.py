from pathlib import Path
from qwen_experiment.checked_table import check
from qwen_experiment.tsv_read_pairs import read_pairs
from qwen_experiment.consensus_value import score

def marks_for(sheet, count):
    # 1. 检查路径是否存在
    sheet_path = Path(sheet)
    if not sheet_path.exists():
        return None

    # 2. 获取配对文件路径
    pair_path = check(sheet, count)
    if pair_path is None:
        return None

    # 3. 读取数据
    pairs = read_pairs(pair_path)

    # 4. 逐行评分
    scores = []
    for i in range(count):
        if i >= len(pairs):
            # 如果配对数不足，提前终止并返回 None（避免 KeyError）
            return None
        row = pairs[i + 1]
        score_val = score(row)
        if score_val is None:
            return None
        scores.append(score_val)

    return scores
