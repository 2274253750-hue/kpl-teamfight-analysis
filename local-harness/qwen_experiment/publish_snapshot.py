import os
import glob
from pathlib import Path
import time

def main():
    # 固定工作目录
    base_path = Path("local-harness")
    log_root = base_path / "qwen_experiment" / "runs"
    output_tsv = base_path / "../进化agent构建成绩/正式流程筛选/当前产物清单.tsv"
    status_file = base_path / "../进化agent构建成绩/正式流程筛选/状态.txt"

    # 确保输出目录存在
    output_tsv.parent.mkdir(parents=True, exist_ok=True)
    status_file.parent.mkdir(parents=True, exist_ok=True)

    # 清空输出文件
    output_tsv.write_text("")  # 保证清空
    status_file.write_text("筛选中，52部成片及配置待锁定\n")

    # 递归查找真实日志原答/成片/QA
    # 假设真实日志/成片/QA 位于 runs 下，文件名包含 "original_answer" 或 "final_output" 或 "QA" 的文件
    # 或者根据目录结构，如：*/*/original_answer/*.txt，*/*/final_output/*.mp4, */*/QA/*.json
    # 但题目要求“glob一层得零行”，说明文件可能不在子目录，或我们按路径分组
    # 因此我们按文件路径分组，路径名作为 key，文件大小作为 value

    # 我们遍历所有 .txt/.mp4/.json 等可能的文件
    patterns = [
        "*.txt",
        "*.mp4",
        "*.json",
        "*.log",
        "*.yaml",
        "*.csv"
    ]

    # 遍历所有目录（仅在 log_root 下）
    found_files = {}
    for pattern in patterns:
        for file_path in log_root.rglob(pattern):
            # 按路径名分组，避免路径层级混乱（题目要求“取分组”）
            key = str(file_path.parent)  # 使用父目录路径作为分组
            if key not in found_files:
                found_files[key] = []
            found_files[key].append(file_path)

    # 遍历每个分组，写入 TSV 文件
    with open(output_tsv, "w", encoding="utf-8") as f:
        f.write("路径\t文件大小(字节)\n")
        for group_path, files in found_files.items():
            for file in files:
                size = file.stat().st_size
                f.write(f"{file}\t{size}\n")

    # 写入状态文件，当前时间戳
    with open(status_file, "w", encoding="utf-8") as f:
        f.write(f"筛选中，52部成片及配置待锁定\n")
        f.write(f"快照生成时间: {time.strftime('%Y-%m-%d %H:%M:%S')}\n")

    print(f"✅ 成功生成 TSV 文件: {output_tsv}")
    print(f"✅ 成功生成状态文件: {status_file}")
    print(f"✅ 共发现 {len(found_files)} 个分组，{sum(len(files) for files in found_files)} 个文件")

if __name__ == "__main__":
    main()
