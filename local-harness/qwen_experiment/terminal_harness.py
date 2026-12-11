from qwen_experiment.local_harness_run import pair
import os
import json
import sys
import time
from typing import List, Dict, Any
import subprocess
import signal
import logging

# 配置日志
logging.basicConfig(level=logging.INFO, format='[%(asctime)s] %(levelname)s: %(message)s')
logger = logging.getLogger(__name__)

# 信号处理：Ctrl+C 安全退出
def signal_handler(signum, frame):
    logger.info("接收到中断信号，正在退出...")
    sys.exit(0)

signal.signal(signal.SIGINT, signal_handler)

# 读取所有已运行实验的指标
def list_completed_experiments(base_dir="qwen_experiment/pairs"):
    """列出所有已执行的实验（按目录结构）"""
    experiments = []
    for size in ["4", "8"]:
        for mode in ["guided", "auto"]:
            for n in ["01", "02", "03", "07", "08", "09"]:
                for region in ["top_quarter", "minimap"]:
                    dir_path = os.path.join(base_dir, size, mode, n, region)
                    metrics_file = os.path.join(dir_path, "metrics.json")
                    if os.path.exists(metrics_file):
                        with open(metrics_file, "r") as f:
                            metrics = json.load(f)
                        experiments.append({
                            "path": dir_path,
                            "params": {
                                "size": size,
                                "mode": mode,
                                "n": n,
                                "region": region
                            },
                            "status": "completed",
                            "calls": metrics.get("calls", 0),
                            "duration": metrics.get("duration", 0),
                            "closed": metrics.get("closed", 0)
                        })
    return experiments

# 交互式提示用户输入
def prompt_user():
    print("\n=== Qwen 实验控制台 ===")
    print("支持操作：")
    print("  1. 执行新实验（指定参数）")
    print("  2. 查看已执行实验")
    print("  3. 跳过/冻结/留出段（支持52部）")
    print("  4. 退出")
    print("========================")

    choice = input("请选择操作 [1-4]：").strip()
    if choice == "1":
        return "run"
    elif choice == "2":
        return "list"
    elif choice == "3":
        return "skip_freeze"
    elif choice == "4":
        return "exit"
    else:
        print("无效输入，请重新选择。")
        return prompt_user()

# 检查实验是否已执行（避免重复执行）
def is_experiment_completed(size: str, mode: str, n: str, region: str) -> bool:
    dir_path = f"qwen_experiment/pairs/{size}/{mode}/{n}/{region}"
    metrics_file = os.path.join(dir_path, "metrics.json")
    return os.path.exists(metrics_file)

# 执行单个实验（调用你已有的 pair 函数）
def run_experiment(size: str, mode: str, n: str, region: str) -> Dict[str, Any]:
    try:
        result = pair(size, mode, n, region)
        logger.info(f"✅ 实验 {size}/{mode}/{n}/{region} 执行完成：{result['metrics_path']}")
        return result
    except Exception as e:
        logger.error(f"❌ 实验失败：{str(e)}")
        return {"status": "failed", "error": str(e)}

# 核心交互循环
def main_loop():
    while True:
        choice = prompt_user()
        if choice == "exit":
            print("再见！")
            break

        elif choice == "list":
            experiments = list_completed_experiments()
            print("\n已执行的实验：")
            for idx, exp in enumerate(experiments, 1):
                print(f"{idx}. {exp['params']} | 调用: {exp['calls']} | 耗时: {exp['duration']}s")
            print("按任意键返回主菜单...")
            input()

        elif choice == "run":
            # 交互式输入参数
            print("\n请指定实验参数：")
            size = input("实验规模 (4/8): ").strip()
            if size not in ["4", "8"]:
                print("❌ 无效输入，使用默认 4")
                size = "4"

            mode = input("执行模式 (guided/auto): ").strip()
            if mode not in ["guided", "auto"]:
                print("❌ 无效输入，使用默认 guided")
                mode = "guided"

            n = input("实验编号 (01-09): ").strip()
            if n not in ["01", "02", "03", "07", "08", "09"]:
                print("❌ 无效输入，使用默认 01")
                n = "01"

            region = input("实验区域 (top_quarter/minimap): ").strip()
            if region not in ["top_quarter", "minimap"]:
                print("❌ 无效输入，使用默认 top_quarter")
                region = "top_quarter"

            # 检查是否已执行
            if is_experiment_completed(size, mode, n, region):
                print(f"⚠️ 该实验已执行过，路径: qwen_experiment/pairs/{size}/{mode}/{n}/{region}")
                choice_override = input("是否仍要执行？(y/n): ").strip().lower()
                if choice_override != 'y':
                    print("跳过本次实验。")
                    continue

            # 执行实验
            result = run_experiment(size, mode, n, region)
            if result["status"] == "completed":
                print("✅ 实验成功完成！")
            else:
                print("❌ 实验失败，错误：", result["error"])

        elif choice == "skip_freeze":
            experiments = list_completed_experiments()
            if not experiments:
                print("❌ 没有已执行实验，无法冻结或留出段。")
                continue

            print("\n当前已执行实验：")
            for idx, exp in enumerate(experiments, 1):
                print(f"{idx}. {exp['params']} | 调用: {exp['calls']} | 耗时: {exp['duration']}s")

            choice_idx = input("选择实验编号（1-{}）进行冻结/留出段：".format(len(experiments)))
            try:
                idx = int(choice_idx) - 1
                if idx < 0 or idx >= len(experiments):
                    print("❌ 索引无效。")
                    continue
                exp = experiments[idx]
                print(f"你选择的实验：{exp['params']}")
                freeze_mode = input("是否冻结？(y/n): ").strip().lower()
                if freeze_mode == 'y':
                    # 模拟冻结（可扩展为标记文件如 .frozen）
                    frozen_file = os.path.join(exp["path"], ".frozen")
                    with open(frozen_file, "w") as f:
                        f.write("frozen_by_terminal_harness")
                    print("✅ 实验已冻结（标记为 .frozen）")
                else:
                    leave_out = input("是否留出段？(y/n): ").strip().lower()
                    if leave_out == 'y':
                        # 模拟留出段（可扩展为修改 metrics.json 的 closed 字段）
                        metrics_file = os.path.join(exp["path"], "metrics.json")
                        with open(metrics_file, "r") as f:
                            metrics = json.load(f)
                        metrics["closed"] = 1  # 留出段标记
                        with open(metrics_file, "w") as f:
                            json.dump(metrics, f)
                        print("✅ 实验已标记为留出段（closed=1）")
            except Exception as e:
                print("❌ 输入错误，跳过此操作。")

if __name__ == "__main__":
    print("启动 Qwen 实验控制台...")
    main_loop()
