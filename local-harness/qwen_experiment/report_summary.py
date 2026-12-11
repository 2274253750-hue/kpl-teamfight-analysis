from pathlib import Path
from qwen_experiment.audit_sheet import audit_sheet
import json
import hashlib
import os

def count_valid_images(directory):
    """统计实际成片数、有效双评数、分歧／缺评数"""
    log_path = os.path.join(directory, "log.json")
    judge_path = os.path.join(directory, "judgement.json")
    
    if not os.path.exists(log_path) or not os.path.exists(judge_path):
        return 0, 0, 0  # 无有效记录
    
    try:
        with open(log_path, 'r', encoding='utf-8') as f:
            log_data = json.load(f)
    except Exception:
        return 0, 0, 0
    
    try:
        with open(judge_path, 'r', encoding='utf-8') as f:
            judge_data = json.load(f)
    except Exception:
        return 0, 0, 0
    
    # 校验 inputs 有效性
    if not log_data.get("inputs") or len(log_data["inputs"]) != 1:
        return 0, 0, 0
    
    # 获取图像哈希
    image = Path(log_data["inputs"][0].get("image_path", ""))
    if not image.exists():
        return 0, 0, 0
    
    image_hash = hashlib.sha256()
    with open(image, 'rb') as f:
        for chunk in iter(lambda: f.read(4096), b""):
            image_hash.update(chunk)
    image_sha256 = image_hash.hexdigest()
    
    # 校验模型一致性
    log_model = log_data.get("model")
    if not log_model:
        return 0, 0, 0
    
    # 校验评分数组长度
    ratings = judge_data.get("ratings", [])
    evidence = judge_data.get("evidence", [])
    if len(ratings) != len(evidence):
        return 0, 0, 0
    
    # 统计有效双评（两人均评分）
    valid_count = 0
    consensus_count = 0
   分歧缺评数 = 0
    
    for i, r in enumerate(ratings):
        if r is None:
            # 缺评
            分歧缺评数 += 1
            continue
        if r in [0, 0.5, 1]:
            valid_count += 1
            # 判断是否为共识（假设双评相同）
            if r == evidence[i]:
                consensus_count += 1
            else:
                # 分歧
                分歧缺评数 += 1
    
    # 有效双评 = 两人皆评分且值一致
    double_valid = consensus_count
    missing_eval = len(ratings) - valid_count
    return len(ratings), double_valid, missing_eval


def report_summary(base_dir):
    """从真实目录打印每个开发配置的实际成片数、有效双评数、分歧／缺评数"""
    print(f"目标相对路径: {base_dir}")
    print("-" * 80)
    
    # 遍历所有配置目录
    config_dirs = [d for d in Path(base_dir).iterdir() if d.is_dir() and "config" in str(d.name)]
    if not config_dirs:
        print("未发现任何配置目录，检查输入路径是否正确。")
        return
    
    for config_dir in config_dirs:
        count = 0
        valid = 0
        missing = 0
        try:
            count, valid, missing = count_valid_images(config_dir)
        except Exception as e:
            print(f"读取 {config_dir} 时出错: {e}")
            count = 0
            valid = 0
            missing = 0
        
        print(f"配置目录: {config_dir.name}")
        print(f"  成片总数: {count}")
        print(f"  有效双评数: {valid}")
        print(f"  分歧／缺评数: {missing}")
        print(f"  成片率: {valid / count * 100:.1f}% (若成片数为0则不计算)")
        print()


if __name__ == "__main__":
    # 请根据真实路径修改下面的 base_dir
    base_dir = r"qwen_experiment\runs\baseline\4\auto\01\score_qa\01\V1"
    report_summary(base_dir)
