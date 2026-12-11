import json
from pathlib import Path

def load_total_v(path):
    # 读取 JSONL 文件
    with Path(path).open(encoding='utf-8-sig') as f:
        lines = [json.loads(line) for line in f if line.strip()]
    
    # 构建三元组到score第二项的映射（即总V）
    total_v_map = {}
    for line in lines:
        config = line['config']
        size = line['size']
        mode = line['mode']
        n = line['n']
        score = line['score']
        # 只取 score 数组的第二项（索引1）作为总V，若为 None 保留 None
        # 不能从分项推算，因此直接取 score[1]（注意：score 可能是 list 或 None）
        if isinstance(score, list) and len(score) > 1 and isinstance(score[1], list):
            # score[1] 是一个包含字符串的列表，说明未齐备，保留 None
            total_v = None
        elif isinstance(score, list) and len(score) > 1:
            # score[1] 是一个 dict 或其他结构，取其值
            total_v = score[1]
        elif score is None:
            total_v = None
        else:
            # score 不是 list 或为 None，或长度不足，保留 None
            total_v = None
        
        # 三元组键
        key = (size, mode, n)
        if key in total_v_map:
            raise ValueError(f"重复键: {key}")
        total_v_map[key] = total_v
    
    return total_v_map
