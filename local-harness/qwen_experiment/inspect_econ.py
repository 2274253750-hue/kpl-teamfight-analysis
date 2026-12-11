import hashlib
import json
import os

def manifest_slots(image, receipt, manifest):
    # 计算原始图像的 SHA256
    with open(image, 'rb') as f:
        img_hash = hashlib.sha256(f.read()).hexdigest()
    
    # 读取 OCR JSON 文件
    try:
        with open(receipt, 'r', encoding='utf-8') as f:
            receipt_data = json.load(f)
    except FileNotFoundError:
        return None  # 文件缺失
    
    # 获取 OCR JSON 中的 SHA256（假设 OCR 识别结果中包含 "sha256" 字段）
    # 若 OCR JSON 结构中没有直接的 sha256 字段，则需要根据实际结构调整
    # 样本中示例字段表明：OCR JSON 中有 "sha256" 字段
    try:
        ocr_sha256 = receipt_data.get("sha256")
        if not ocr_sha256:
            return None
    except (KeyError, TypeError):
        return None  # JSON 结构不匹配
    
    # 如果 OCR 的 sha256 与图像不一致，返回 None
    if img_hash != ocr_sha256:
        return None
    
    # 读取 manifest JSON 文件
    try:
        with open(manifest, 'r', encoding='utf-8') as f:
            manifest_data = json.load(f)
    except FileNotFoundError:
        return None  # 文件缺失
    
    # 查找所有 entry["sha256"] 等于 img_hash 的索引
    matching_indices = []
    for i, entry in enumerate(manifest_data):
        if entry.get("sha256") == img_hash:
            matching_indices.append(i)
    
    return matching_indices

def inspect_econ(image, receipt, manifest):
    import json
    with open(receipt, 'r') as f:
        d = json.load(f)
    slots = manifest_slots(image, receipt, manifest)
    if slots is None:
        return None
    fields = inspect_fields([one_row(x) for x in d.get("rows", [])], 284)
    return {'slots': slots, 'sha256': d['sha256'], 'fields': fields}

def one_row(row):
    box, text, confidence = row
    x, y = box[0]
    return (x, y, text, confidence)

from kpl_lab.select_texts import select_texts
from kpl_lab.field_text import field_text

def inspect_fields(rows, height):
    o = 0
    result = []
    while o < height:
        clock_words = select_texts(rows, 200, 503, o + 10, o + 56)
        left = field_text(rows, 0, 249, o + 55, o + 100)
        right = field_text(rows, 250, 503, o + 55, o + 100)
        result.append({'clock_words': clock_words, 'left': left, 'right': right})
        o += 284
    return result
