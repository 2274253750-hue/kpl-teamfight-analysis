import os
import json
from pathlib import Path

def main():
    base_path = "qwen_experiment/runs"
    # 固定参数
    arm = "empty_config"  # 无skill重跑
    arm2 = "visual_diff_consistency_check"  # 差值校验skill
    sizes = ["4", "8"]  # 固定大小
    modes = ["guided", "auto"]  # 固定模式
    n_values = ["01", "02", "03", "07", "08", "09"]
    
    # 保存结果
    results = []
    
    # 遍历所有组合
    for size in sizes:
        for mode in modes:
            for n in n_values:
                # 构建路径
                path_A = Path(base_path) / arm / size / mode / str(n) / "analysis.json"
                path_B = Path(base_path) / arm2 / size / mode / str(n) / "analysis.json"
                
                # 读取文件，如果不存在则设为空字符串
                caption_A = ""
                caption_B = ""
                
                if path_A.exists():
                    with open(path_A, 'r', encoding='utf-8') as f:
                        data = json.load(f)
                        if 'caption' in data:
                            caption_A = data['caption']
                if path_B.exists():
                    with open(path_B, 'r', encoding='utf-8') as f:
                        data = json.load(f)
                        if 'caption' in data:
                            caption_B = data['caption']
                
                # 比较并记录
                if caption_A == caption_B:
                    diff = "相同"
                else:
                    diff = "不同"
                # 若文件不存在，使用空字符串填充，避免输出错误
                results.append((size, mode, n, caption_A, caption_B, diff))
    
    # 打印 TSV 格式
    print("\t".join(["size", "mode", "n", "caption_A", "caption_B", "相同/不同/待交"]))
    for size, mode, n, caption_A, caption_B, diff in results:
        # 若两个都不存在，标记“待交”
        if caption_A == "" or caption_B == "":
            diff = "待交"
        print("\t".join([size, mode, str(n), caption_A, caption_B, diff]))

if __name__ == "__main__":
    main()
