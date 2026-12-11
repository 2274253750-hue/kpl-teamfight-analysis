# qwen_experiment/registered_conditions.py
import os
import json
import glob
import sys
from pathlib import Path

def read_conditions_file(filepath):
    """读取 .conditions.tsv 文件，返回结构化数据列表"""
    conditions = []
    with open(filepath, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith('#'):
                continue
            parts = line.split('\t')
            if len(parts) != 4:
                continue
            source, condition_name, skill_count, skill_paths_str = parts
            # 解析 SkillPaths 字段（可能包含多个路径，用制表符分隔）
            skill_paths = []
            if skill_paths_str.strip():
                # 去除引号后按制表符分割
                raw_paths = skill_paths_str.strip('"\n').split('\t')
                for p in raw_paths:
                    p = p.strip(' "').strip()
                    if p:
                        skill_paths.append(p)
            conditions.append({
                'source': source,
                'condition_name': condition_name,
                'skill_count': int(skill_count),
                'skill_paths': skill_paths
            })
    return conditions

def read_response_file(filepath):
    """读取 .response.txt 文件，返回 JSON 数组"""
    with open(filepath, 'r', encoding='utf-8') as f:
        return json.load(f)

def is_path_exists(path):
    """检查路径是否存在，支持相对路径"""
    try:
        p = Path(path).resolve()
        return p.exists()
    except Exception:
        return False

def generate_jsonl_entries(conditions, response_data):
    """生成 JSONL 格式输出，每个条目包含名称和可用路径，空表保留"""
    output_lines = []
    for condition in conditions:
        config_name = condition['condition_name']
        skill_paths = condition['skill_paths']
        # 检查每个路径是否实际存在
        valid_paths = []
        for path in skill_paths:
            if is_path_exists(path):
                valid_paths.append(path)
            else:
                # 可选：打印警告（终端操作时可被忽略）
                pass

        if not valid_paths:
            # 空表保留，不输出
            continue

        # 构造 JSONL 条目
        entry = {
            "config_name": config_name,
            "skill_paths": valid_paths
        }
        output_lines.append(json.dumps(entry, ensure_ascii=False))

    return output_lines

def main():
    # 确定输入文件路径
    conditions_file = "experiment_bootstrap/1440.conditions.tsv"
    response_file = "experiment_bootstrap/1487.response.txt"

    # 读取条件表
    conditions = read_conditions_file(conditions_file)
    response_data = read_response_file(response_file)

    # 生成输出
    jsonl_lines = generate_jsonl_entries(conditions, response_data)

    # 输出到标准输出（JSONL 格式，每行一个 JSON 对象）
    for line in jsonl_lines:
        print(line)

if __name__ == "__main__":
    main()
