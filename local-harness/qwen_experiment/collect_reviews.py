#!/usr/bin/env python3
import os
import json
import sys
from pathlib import Path
import argparse

def main():
    parser = argparse.ArgumentParser(description="双评进度检查工具")
    parser.add_argument('--output', default="../进化agent构建成绩/正式流程筛选/双评进度.tsv", help="输出文件路径")
    args = parser.parse_args()

    output_file = args.output
    output_dir = os.path.dirname(output_file)
    os.makedirs(output_dir, exist_ok=True)

    # 定义目录结构
    dirs = [4, 8]
    results = []

    for dir_name in dirs:
        dir_path = Path(f"qwen_experiment/runs/baseline/{dir_name}/auto/01/score_qa/01/V3/sheet/")
        judgement_path = dir_path / "judgement.json"
        log_path = dir_path / "log.json"

        # 检查文件是否存在
        if not (judgement_path.exists() and log_path.exists()):
            print(f"警告: {dir_name} 目录缺少文件，跳过")
            continue

        try:
            with open(judgement_path, 'r', encoding='utf-8') as f:
                judgement = json.load(f)
            with open(log_path, 'r', encoding='utf-8') as f:
                log = json.load(f)
        except Exception as e:
            print(f"读取 {dir_name} 文件失败: {e}")
            continue

        # 提取所有条目，按 id 分组（假设 id 为键）
        judgement_entries = judgement.get('entries', [])
        log_entries = log.get('entries', [])
        if len(judgement_entries) != len(log_entries):
            print(f"警告: {dir_name} 中 judgement.json 和 log.json 条目数量不一致")
            continue

        # 检查每条记录的一致性
        consensus = []
        pending = []
        for i, (j_entry, l_entry) in enumerate(zip(judgement_entries, log_entries)):
            j_score = j_entry.get('score')
            l_score = l_entry.get('score')
            if j_score is None or l_score is None:
                pending.append(i)
                continue

            if j_score == l_score:
                consensus.append(i)
            else:
                pending.append(i)

        # 生成结果行
        row = {
            'dir': dir_name,
            'total_entries': len(judgement_entries),
            'consensus_count': len(consensus),
            'pending_count': len(pending),
            'judgement_path': str(judgement_path),
            'log_path': str(log_path),
        }

        results.append(row)

    # 写入 TSV 文件
    with open(output_file, 'w', encoding='utf-8') as f:
        # 写表头
        f.write("目录\t总条目数\t一致条目数\t待回查条目数\tjudgement.json路径\tlog.json路径\n")
        for row in results:
            f.write(f"{row['dir']}\t{row['total_entries']}\t{row['consensus_count']}\t{row['pending_count']}\t{row['judgement_path']}\t{row['log_path']}\n")

    print(f"✅ 双评进度检查完成，结果已输出到: {output_file}")

if __name__ == "__main__":
    main()
