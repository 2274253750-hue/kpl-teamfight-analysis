import os
import json
import sys
from pathlib import Path

def find_judgement_files(root_dir):
    """递归查找所有实际路径末尾是 /4/judgement.json 的文件"""
    matches = []
    for root, dirs, files in os.walk(root_dir):
        for file in files:
            if file == "judgement.json":
                full_path = os.path.join(root, file)
                # 检查是否以 /4/judgement.json 结尾（注意：路径中可能有多个 judgement.json）
                if full_path.endswith("/4/judgement.json"):
                    matches.append(full_path)
    return matches

def load_json_file(filepath):
    """安全加载 JSON 文件"""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        print(f"Error loading {filepath}: {e}")
        return None

def compare_judgements(judgement4, judgement8):
    """比较两个 judgement.json 文件的 ratings 和 evidence"""
    ratings4 = judgement4.get("ratings", [])
    ratings8 = judgement8.get("ratings", [])
    evidence4 = judgement4.get("evidence", [])
    evidence8 = judgement8.get("evidence", [])
    
    results = []
    for i, (r4, r8) in enumerate(zip(ratings4, ratings8)):
        if r4 == r8 and r4 != "":
            results.append((i, r4, r8, "一致"))
        else:
            results.append((i, r4, r8, "待复核"))
    return results

def main(root_dir, output_tsv):
    """主函数：查找文件、比较、输出 TSV"""
    # 查找所有以 /4/judgement.json 结尾的文件
    judgement4_files = find_judgement_files(root_dir)
    
    if not judgement4_files:
        print("未找到任何 /4/judgement.json 文件")
        return
    
    # 遍历每个 judgement4 文件，查找同父目录下的 judgement8 文件
    with open(output_tsv, 'w', encoding='utf-8') as tsv_out:
        # 写表头
        tsv_out.write("原文件路径\t序号\t值4\t值8\t解释\n")
        
        for judgement4_path in judgement4_files:
            parent_dir = os.path.dirname(judgement4_path)
            judgement8_path = os.path.join(parent_dir, "8", "judgement.json")
            
            # 检查是否存在 judgement8 文件
            if not os.path.exists(judgement8_path):
                print(f"未找到对应的 /8/judgement.json: {judgement8_path}")
                continue
            
            # 加载两个 JSON 文件
            judgement4_data = load_json_file(judgement4_path)
            judgement8_data = load_json_file(judgement8_path)
            
            if judgement4_data is None or judgement8_data is None:
                continue
            
            # 比较 ratings 和 evidence 数组
            comparisons = compare_judgements(judgement4_data, judgement8_data)
            
            for idx, val4, val8, explanation in comparisons:
                tsv_out.write(f"{judgement4_path}\t{idx}\t{val4}\t{val8}\t{explanation}\n")

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("用法: python script.py <根目录> <输出TSV文件路径>")
        sys.exit(1)
    
    root_dir = sys.argv[1]
    output_tsv = sys.argv[2]
    
    main(root_dir, output_tsv)
