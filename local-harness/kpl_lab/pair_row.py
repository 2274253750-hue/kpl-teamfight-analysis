import hashlib
from pathlib import Path

def pair_row(a, b, size, mode, n, path_a, path_b):
    # 构造日志文件路径
    log_a = path_a.parent / 'log.json'
    log_b = path_b.parent / 'log.json'
    
    # 读取日志并提取必要字段
    try:
        with open(log_a, 'r', encoding='utf-8') as f:
            log_a_data = eval(f.read())  # 临时方案，实际应使用 json.load
        with open(log_b, 'r', encoding='utf-8') as f:
            log_b_data = eval(f.read())
    except FileNotFoundError:
        raise FileNotFoundError("One or both of the log.json files do not exist.")
    
    # 提取ID和图像SHA256
    ida = log_a_data['raw']['id']
    idb = log_b_data['raw']['id']
    imga_sha256 = log_a_data['inputs'][0]['image_sha256']
    imgb_sha256 = log_b_data['inputs'][0]['image_sha256']
    
    # 读取视频文件并计算SHA256
    def compute_sha256(file_path):
        sha256 = hashlib.sha256()
        with open(file_path, 'rb') as f:
            for chunk in iter(lambda: f.read(4096), b""):
                sha256.update(chunk)
        return sha256.hexdigest()
    
    # 计算视频文件的SHA256（注意：这里只计算视频文件，不计算日志中的图像SHA256）
    hash_a = compute_sha256(path_a)
    hash_b = compute_sha256(path_b)
    
    # 返回结果列表
    return [
        a, b, size, mode, n,
        ida, idb,
        imga_sha256, imgb_sha256,
        hash_a, hash_b,
        hash_a == hash_b
    ]
