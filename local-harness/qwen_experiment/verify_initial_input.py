import json
import hashlib
import os

def verify(log_path, raw_path):
    with open(log_path, 'r', encoding='utf-8') as f:
        log = json.load(f)
    prompt = log[0]['prompt']
    with open(raw_path, 'r', encoding='utf-8') as f:
        raw = f.read()
    if not raw.strip():  # 空原答不匹配
        return False, None, None
    # 统一换行符
    prompt_clean = prompt.replace('\r\n', '\n').replace('\r', '\n')
    raw_clean = raw.replace('\r\n', '\n').replace('\r', '\n')
    if raw_clean not in prompt_clean:
        return False, None, None
    # 计算SHA256
    with open(raw_path, 'rb') as f:
        raw_sha256 = hashlib.sha256(f.read()).hexdigest()
    return True, raw_sha256, log[0].get('image_sha256')
