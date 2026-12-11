import os
import json
import sys
import glob
from pathlib import Path

def find_judgement_files(root_dir):
    """递归查找所有 judgement.json 和 log.json 文件对"""
    judgement_files = []
    log_files = []
    for root, dirs, files in os.walk(root_dir):
        for file in files:
            if file == "judgement.json":
                judgement_path = os.path.join(root, file)
                log_path = judgement_path.replace("judgement.json", "log.json")
                if os.path.exists(log_path):
                    judgement_files.append(judgement_path)
                    log_files.append(log_path)
    return judgement_files, log_files

def load_judgement(judgement_path):
    """加载并解析 judgement.json"""
    with open(judgement_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    return data

def extract_ratings(data):
    """提取 ratings 字段，如果不存在则返回 None"""
    if 'ratings' in data:
        return data['ratings']
    else:
        return None

def extract_evidence(data):
    """提取 evidence 字段，如果不存在则返回 None"""
    if 'evidence' in data:
        return data['evidence']
    else:
        return None

def process_files(judgement_files, log_files, output_tsv):
    """处理所有文件，输出双评对照表"""
    if len(judgement_files) != len(log_files):
        print("警告: judgement.json 与 log.json 数量不匹配")
    
    results = []
    for i, (judgement_path, log_path) in enumerate(zip(judgement_files, log_files)):
        try:
            # 读取 judgement.json
            judgement_data = load_judgement(judgement_path)
            ratings = extract_ratings(judgement_data)
            evidence = extract_evidence(judgement_data)
            
            # 读取 log.json（仅作凭据，不解析内容）
            with open(log_path, 'r', encoding='utf-8') as f:
                log_data = json.load(f)
            
            # 检查是否有完整数据
            if ratings is None or evidence is None:
                print(f"跳过 {judgement_path}：缺少 ratings 或 evidence")
                continue
            
            # 构建输出行
            row = [
                os.path.basename(judgement_path),
                str(ratings),
                str(evidence),
                str(log_data)  # log.json 内容可选用于对照
            ]
            results.append(row)
        except Exception as e:
            print(f"处理 {judgement_path} 时出错: {e}")
            continue
    
    # 输出到 TSV 文件
    with open(output_tsv, 'w', encoding='utf-8') as f:
        # 写表头
        f.write("文件路径\t评分\t证据\t日志\n")
        for row in results:
            f.write('\t'.join(row) + '\n')
    
    print(f"✅ 双评对照表已输出到: {output_tsv}")

def main():
    # 支持命令行参数：指定根目录和输出 TSV 路径
    if len(sys.argv) < 3:
        print("用法: python collect_judgements.py <根目录> <输出TSV路径>")
        sys.exit(1)
    
    root_dir = sys.argv[1]
    output_tsv = sys.argv[2]
    
    if not os.path.exists(root_dir):
        print(f"错误: 根目录 {root_dir} 不存在")
        sys.exit(1)
    
    # 递归查找文件
    judgement_files, log_files = find_judgement_files(root_dir)
    
    if not judgement_files:
        print("警告: 没有找到任何 judgement.json 文件")
        sys.exit(0)
    
    print(f"找到 {len(judgement_files)} 个 judgement.json 文件")
    print(f"找到 {len(log_files)} 个 log.json 文件")
    
    # 处理文件并输出
    process_files(judgement_files, log_files, output_tsv)

if __name__ == "__main__":
    main()
