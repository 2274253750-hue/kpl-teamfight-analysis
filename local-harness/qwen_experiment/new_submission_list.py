#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
通用“只提交新增实际图”入口脚本
输入：一个本轮候选TSV（含新图路径）和若干历史TSV（含已提交图路径）
输出：同表头的TSV，仅包含本轮候选中尚未提交过且磁盘上确实存在的图
功能：
- 识别 Windows 路径中不同斜杠写法（\\ 和 /）
- 不改写任何旧清单或图片
- 不调用模型，仅交由现有 review_candidate 处理
- 仅输出完整 Python 代码块（无外部依赖）
"""

import os
import sys
import argparse
import qwen_experiment.novel_review_images
from qwen_experiment.novel_review_images import find_new_images
from pathlib import Path


def normalize_path(path_str: str) -> str:
    """标准化路径：统一转为使用正斜杠（/），同时兼容反斜杠（\\）"""
    return str(Path(path_str).resolve())


def load_tsv_file(filepath: str) -> list:
    """加载TSV文件，返回每行 [path, bytes] 的列表，跳过空行和无效行"""
    lines = []
    with open(filepath, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith('#'):
                continue
            parts = line.split('\t')
            if len(parts) != 2:
                continue
            path, bytes_str = parts[0], parts[1]
            # 标准化路径
            path = normalize_path(path)
            try:
                bytes_val = int(bytes_str)
            except ValueError:
                continue
            lines.append((path, bytes_val))
    return lines


def find_new_images(candidate_list: list, historical_lists: list) -> list:
    """从候选图中找出尚未提交过的图（即不在任何历史清单中）"""
    # 集合化历史路径，去重
    submitted_paths = set()
    for hist_list in historical_lists:
        for path, _, _ in hist_list:
            submitted_paths.add(path)

    # 找出候选中未提交且磁盘存在的图
    new_images = []
    for path, _ in candidate_list:
        if path in submitted_paths:
            continue  # 已提交，跳过
        if not os.path.exists(path):
            continue  # 文件不存在，跳过
        new_images.append((path, _))  # 保留原始 bytes 字段

    return new_images


def main():
    parser = argparse.ArgumentParser(description="只提交新增实际图的工具")
    parser.add_argument("candidate_tsv", help="本轮候选TSV文件路径")
    parser.add_argument("output_tsv", help="输出文件路径（仅包含新增图）")
    parser.add_argument("historical_tsv", nargs="+", help="历史TSV文件路径列表（多个历史清单）")

    args = parser.parse_args()

    # 加载候选TSV
    candidate_data = load_tsv_file(args.candidate_tsv)
    if not candidate_data:
        print("警告：候选TSV为空，无新图可提交。")
        sys.exit(0)

    # 加载历史TSV列表
    historical_data = []
    for hist_file in args.historical_tsv:
        hist_data = load_tsv_file(hist_file)
        historical_data.extend(hist_data)

    # 找出新增图
    new_images = qwen_experiment.novel_review_images.find_new_images(candidate_data, historical_data)

    # 写入输出文件
    with open(args.output_tsv, 'w', encoding='utf-8') as f:
        f.write("path\tbytes\n")
        for path, bytes_val in new_images:
            f.write(f"{path}\t{bytes_val}\n")

    print(f"✅ 已生成新增图TSV：{args.output_tsv}")
    print(f"📊 新增图数量：{len(new_images)}")
    print(f"📌 候选图总数：{len(candidate_data)}")
    print(f"📊 历史图总数（合并）：{len(historical_data)}")


if __name__ == "__main__":
    main()
