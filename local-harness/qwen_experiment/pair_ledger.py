import os
import hashlib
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
    writer.writerow(['id_A', 'elapsed_A', 'id_B', 'elapsed_B', 'sha_A', 'sha_B'])

    for size, mode, n, pathA, pathB in pairs:
        # 读取log.json
        logA = os.path.join(os.path.dirname(pathA), 'log.json')
        logB = os.path.join(os.path.dirname(pathB), 'log.json')
        
        with open(logA, 'r', encoding='utf-8') as f:
            rawA = json.load(f)['raw']
            id_A = rawA['id']
            elapsed_A = rawA['inputs'][0]['elapsed_seconds']
        
        with open(logB, 'r', encoding='utf-8') as f:
            rawB = json.load(f)['raw']
            id_B = rawB['id']
            elapsed_B = rawB['inputs'][0]['elapsed_seconds']
        
        # 计算SHA
        shaA = hashlib.sha256(open(pathA, 'rb').read()).hexdigest()
        shaB = hashlib.sha256(open(pathB, 'rb').read()).hexdigest()
        
        writer.writerow([id_A, elapsed_A, id_B, elapsed_B, shaA, shaB])
