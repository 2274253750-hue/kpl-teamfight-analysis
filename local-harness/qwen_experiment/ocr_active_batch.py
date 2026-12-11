import os
import json
import hashlib
import subprocess
import time
from typing import List, Dict, Any
from local_harness import Registry, load_plugin

# 配置
EXPERIMENT_ROOT = "experiment_bootstrap"
OUTPUT_ROOT = "qwen_experiment/active_ocr"
SLICES = ["01", "02", "03", "07", "08", "09"]
MAX_RETRY = 3  # 每张图最多重试3次
TIMEOUT = 60  # OCR超时秒数

# 初始化Registry
r = Registry()
load_plugin('kpl_lab/rapidocr_tool.py', r)

def get_sha256(file_path: str) -> str:
    """计算文件SHA256"""
    sha256 = hashlib.sha256()
    with open(file_path, 'rb') as f:
        for chunk in iter(lambda: f.read(4096), b""):
            sha256.update(chunk)
    return sha256.hexdigest()

def get_manifests(slice_list: List[str]) -> List[Dict[str, Any]]:
    """加载所有manifest文件"""
    manifests = []
    for slice_id in slice_list:
        manifest_path = os.path.join(EXPERIMENT_ROOT, f"999.{slice_id}.manifest.json")
        if not os.path.exists(manifest_path):
            print(f"Manifest not found: {manifest_path}")
            continue
        with open(manifest_path, 'r', encoding='utf-8') as f:
            manifest = json.load(f)
            for row in manifest:
                row['slice_id'] = slice_id
                manifests.append(row)
    return manifests

def invoke_ocr(image_path: str) -> Dict[str, Any]:
    """调用OCR插件并返回结果"""
    try:
        result = r.invoke('rapidocr', {'image_path': image_path})
        if not isinstance(result, str) or not result.strip():
            raise Exception("OCR返回空结果")
        return json.loads(result)
    except Exception as e:
        print(f"OCR调用失败: {e}")
        return None

def save_result(output_path: str, result: Dict[str, Any], sha256: str) -> None:
    """保存OCR结果到指定文件"""
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

def process_row(row: Dict[str, Any], slice_id: str) -> bool:
    """处理单行数据"""
    image_path = row['path']
    expected_sha256 = row['sha256']
    
    # 检查是否已处理（缓存）
    cache_file = os.path.join(OUTPUT_ROOT, f"{slice_id}", f"{expected_sha256}.json")
    if os.path.exists(cache_file):
        print(f"跳过已处理的: {image_path}")
        return False
    
    # 尝试OCR
    for attempt in range(MAX_RETRY):
        try:
            result = invoke_ocr(image_path)
            if result is None:
                raise Exception("OCR调用失败")
            
            # 校验SHA256
            actual_sha256 = get_sha256(image_path)
            if actual_sha256 != expected_sha256:
                print(f"SHA256不匹配: {actual_sha256} != {expected_sha256}")
                raise Exception("SHA256不匹配")
            
            # 保存结果
            output_file = os.path.join(OUTPUT_ROOT, f"{slice_id}", f"{expected_sha256}.json")
            save_result(output_file, result, expected_sha256)
            print(f"成功处理: {image_path} -> {output_file}")
            return True
            
        except Exception as e:
            print(f"第{attempt + 1}次尝试失败: {e}")
            if attempt == MAX_RETRY - 1:
                print(f"跳过此文件: {image_path}")
                return False
            time.sleep(2)  # 等待后重试
    return False

def main():
    """主函数"""
    print("开始批量OCR处理...")
    
    # 获取所有manifest数据
    all_manifests = get_manifests(SLICES)
    if not all_manifests:
        print("无数据可处理")
        return
    
    # 按片号分组
    slice_manifests = {}
    for manifest in all_manifests:
        slice_id = manifest.get('slice_id', 'unknown')
        if slice_id not in slice_manifests:
            slice_manifests[slice_id] = []
        slice_manifests[slice_id].append(manifest)
    
    # 处理每个片号
    for slice_id in SLICES:
        if slice_id not in slice_manifests:
            print(f"片号 {slice_id} 无数据")
            continue
        
        print(f"处理片号 {slice_id}...")
        for row in slice_manifests[slice_id]:
            if not process_row(row, slice_id):
                print(f"处理失败: {row['path']}")
    
    print("批量OCR处理完成。")

if __name__ == "__main__":
    main()
