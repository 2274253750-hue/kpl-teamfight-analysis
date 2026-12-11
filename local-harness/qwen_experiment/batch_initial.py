import os
import json
from qwen_experiment.baseline_v1 import run_ask_images

size_list = ['4', '8']
mode_list = ['guided', 'auto']
n_list = ['01', '02', '03', '07', '08', '09']

for size in size_list:
    for mode in mode_list:
        for n in n_list:
            log_path = f'qwen_experiment/runs/initial/{size}/{mode}/{n}/log.json'
            raw_path = f'qwen_experiment/runs/initial/{size}/{mode}/{n}/raw.txt'
            
            if os.path.exists(log_path) and os.path.exists(raw_path):
                with open(log_path, 'r') as f:
                    if json.load(f):  # 非空
                        continue
                with open(raw_path, 'r') as f:
                    if f.read().strip():  # 非空
                        continue
            run_ask_images(size, mode, n, 'baseline', [])
