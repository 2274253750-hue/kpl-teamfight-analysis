import json
import hashlib
import sys

def visual_key(movie_sha, image_sha, card_sha, judger, prompt_version, op_indices, frame_seconds):
    """
    为视觉评审生成稳定缓存键。
    序列化所有参数为稳定 JSON（UTF-8，禁 NaN）。
    输出 sha256 hex。
    不包含制作者或沙盒路径。
    区分不同裁判。
    """
    # 验证输入：确保 op_indices 是列表，frame_seconds 是数字
    if not isinstance(op_indices, list):
        raise TypeError("op_indices 必须是列表")
    if not isinstance(frame_seconds, (int, float)):
        raise TypeError("frame_seconds 必须是数字")

    # 构建数据字典
    data = {
        "movie_sha": movie_sha,
        "image_sha": image_sha,
        "card_sha": card_sha,
        "judger": judger,
        "prompt_version": prompt_version,
        "op_indices": op_indices,
        "frame_seconds": frame_seconds
    }

    # 转换为 JSON 字符串，禁 NaN
    json_str = json.dumps(data, ensure_ascii=False, separators=(',', ':'))
    # 去除非法字符（确保无 NaN）
    json_str = json_str.replace('NaN', 'null')  # 替换 NaN 为 null
    json_str = json_str.replace('Infinity', 'null')  # 替换 Infinity 为 null
    json_str = json_str.replace('-Infinity', 'null')  # 替换 -Infinity 为 null

    # 计算 sha256
    sha256_hash = hashlib.sha256(json_str.encode('utf-8')).hexdigest()

    return sha256_hash
