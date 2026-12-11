import json
import os
import sys
from pathlib import Path
from qwen_experiment.combo_name import combo_name
from qwen_experiment.source_arm_with_skills import run_arm
from qwen_experiment.source_variant import apply
from qwen_experiment.baseline_v1 import run_render
from kpl_lab.list_pairs import list_pairs

def main():
    # 读取配置
    config_path = "experiment_bootstrap/1110.response.txt"
    with open(config_path, "r", encoding="utf-8") as f:
        configs = json.load(f)

    # 获取格子列表（从 list_pairs 生成）
    grid = list_pairs('baseline', 'summary', 'qwen_experiment')

    # 工作目录
    local_harness = Path('')
    runs_dir = local_harness / "qwen_experiment" / "runs"

    # 遍历格子
    for size, mode, n, _, _ in grid:
        for config_entry in configs:
            region = config_entry.get("region")
            skill = config_entry.get("skill")
            if not region or not skill:
                continue
            # 生成唯一 config 名
            config = combo_name(region, skill)
            evidence_path = f"qwen_experiment/evidence/{n}/{region}/evidence.json"
            skills = [skill]  # 单技能

            # 输出目录
            output_dir = runs_dir / config / size / mode / n
            output_dir.mkdir(parents=True, exist_ok=True)

            # 检查是否已存在（避免覆盖）
            existing_log = output_dir / 'log.json'
            if (output_dir / 'movie.mp4').exists() or existing_log.exists():
                print(f"跳过已存在的格子: {config} {size} {mode} {n}")
                continue

            # 尝试运行
            try:
                evidence = evidence_path
                result1, result2 = run_arm(size, mode, n, config, evidence, skills)
                # 可选：保存结果（如果需要），此处仅打印
                print(f"成功运行: {config} {size} {mode} {n}")
            except Exception as e:
                print(f"失败格子 {config} {size} {mode} {n}: {e}")
                import traceback
                traceback.print_exc()

if __name__ == "__main__":
    main()
