import os
import json

def check(sheet, count):
    # 构建 pair.tsv 路径
    pair_path = os.path.join(sheet, "judgement.json", "pair.tsv")
    if not os.path.exists(pair_path):
        return None
    
    # 读取 pair.tsv 内容
    with open(pair_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    # 检查是否至少有2行（非空行）
    if len(lines) < 2:
        return None
    
    # 检查图像是否存在
    image_path = os.path.join(sheet, "combined.jpg")
    if not os.path.exists(image_path):
        return None
    
    # 用 report 函数校验
    from qwen_experiment.audit_report import report
    result = report(image_path, count)
    if result[0] and result[1]:  # 4B和8B都通过
        return pair_path
    return None
