import os
import json
import hashlib
import re

def crop_word(root, original_sha, box):
    # 读取 crop.json
    crop_json_path = os.path.join(root, 'crop.json')
    with open(crop_json_path, 'r', encoding='utf-8') as f:
        crop_data = json.load(f)
    
    # 校验 sha_before
    if crop_data['sha_before'] != original_sha:
        raise ValueError(f"sha_before 不匹配: expect {original_sha}, got {crop_data['sha_before']}")
    
    # 校验 box
    if crop_data['box'] != box:
        raise ValueError(f"box 不匹配: expect {box}, got {crop_data['box']}")
    
    # 读取 ocr.json
    ocr_json_path = os.path.join(root, 'ocr.json')
    with open(ocr_json_path, 'r', encoding='utf-8') as f:
        ocr_data = json.load(f)
    
    # 校验 sha_after
    crop_png_path = os.path.join(root, 'crop.png')
    with open(crop_png_path, 'rb') as f:
        crop_bytes = f.read()
    sha_after = hashlib.sha256(crop_bytes).hexdigest()
    if crop_data['sha_after'] != sha_after:
        raise ValueError(f"sha_after 不匹配: expect {crop_data['sha_after']}, got {sha_after}")
    
    # 校验 sha256 在 ocr.json 中
    if ocr_data.get('sha256') != sha_after:
        raise ValueError(f"ocr.json 中 sha256 不匹配: expect {sha_after}, got {ocr_data.get('sha256')}")
    
    # 处理每行文本，提取带 k/K 单位的金额
    def amount_word(text):
        match = re.search(r'(\d+\.?\d*)\s*[kK]', text)
        if match:
            return match.group(0)
        elif '遮挡' in text or '待取' in text:
            return text
        else:
            return None
    
    # 从 ocr.json 中提取所有文本行
    found_amounts = []
    for row in ocr_data.get('rows', []):
        coords, text, confidence = row
        amount_str = amount_word(text)
        if amount_str is not None:
            found_amounts.append(amount_str)
    
    # 只有当恰好有一个金额时，才返回第一个（带 k/K 的字符串）
    if len(found_amounts) == 1:
        return found_amounts[0]
    else:
        return None
