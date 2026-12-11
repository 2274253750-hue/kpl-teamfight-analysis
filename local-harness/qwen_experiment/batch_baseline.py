import os
import shutil
from qwen_experiment.baseline_v1 import run_draft, run_render

for size in ['4', '8']:
    for mode in ['guided', 'auto']:
        for n in ['01', '02', '03', '07', '08', '09']:
            path = f"qwen_experiment/runs/baseline/{size}/{mode}/{n}"
            if not os.path.exists(path):
                os.makedirs(path)  # 创建缺失的目录
                continue
            if os.path.exists(os.path.join(path, "movie.mp4")):
                continue
            if not os.path.exists(os.path.join(path, "analysis.json")):
                run_draft(size, mode, n, 'baseline', [])
                run_render(size, mode, n, 'baseline', [])
            else:
                run_render(size, mode, n, 'baseline', [])  # analysis存在时也调用run_render
