import os
import hashlib
from qwen_experiment.movie_receipt import get_receipt_from_movie
import json
import csv

from kpl_lab.list_pairs import list_pairs

# 确定输入路径和输出路径
input_dir = "qwen_experiment/runs/baseline"
output_path = "../进化agent构建成绩/正式流程筛选/24对基线与现成skill核验.tsv"

# 获取24个元组
pairs = list_pairs('baseline', 'summary', 'qwen_experiment')

# 准备写入CSV
with open(output_path, 'w', newline='', encoding='utf-8') as f:
    writer = csv.writer(f, delimiter='\t')
    writer.writerow(['size', 'mode', 'n', 'id_A', 'elapsed_A', 'id_B', 'elapsed_B', 'sha_A', 'sha_B'])

    for size, mode, n, pathA, pathB in pairs:
        # 使用已验证的 get_receipt_from_movie 替代原始日志读取
        id_A, elapsed_A = get_receipt_from_movie(pathA)
        id_B, elapsed_B = get_receipt_from_movie(pathB)

        # 计算SHA
        shaA = hashlib.sha256(open(pathA, 'rb').read()).hexdigest()
        shaB = hashlib.sha256(open(pathB, 'rb').read()).hexdigest()

        writer.writerow([size, mode, n, id_A, elapsed_A, id_B, elapsed_B, shaA, shaB])
