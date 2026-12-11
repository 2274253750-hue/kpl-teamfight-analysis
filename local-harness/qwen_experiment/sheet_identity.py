import hashlib
import json
from pathlib import Path

def identity(jpg, n, label, ops):
    # 保证 ops 是字符串，且可序列化为 JSON
    ops_str = json.dumps(ops, ensure_ascii=False)
    # 读取图片文件并计算 SHA256 哈希
    with Path(jpg).open('rb') as f:
        img_hash = hashlib.sha256(f.read()).hexdigest()
    # 返回可哈希的 tuple
    return (n, label, ops_str, img_hash)
