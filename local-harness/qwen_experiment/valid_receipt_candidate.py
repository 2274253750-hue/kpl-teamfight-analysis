def valid_receipt(directory, image, judge, count):
    import json
    import hashlib
    import os

    log_path = os.path.join(directory, "log.json")
    judge_path = os.path.join(directory, "judgement.json")

    if not os.path.exists(log_path) or not os.path.exists(judge_path):
        return False

    try:
        with open(log_path, 'r', encoding='utf-8') as f:
            log_data = json.load(f)
    except Exception:
        return False

    try:
        with open(judge_path, 'r', encoding='utf-8') as f:
            judge_data = json.load(f)
    except Exception:
        return False

    # 获取图像的SHA256哈希
    image_hash = hashlib.sha256()
    with open(image, 'rb') as f:
        for chunk in iter(lambda: f.read(4096), b""):
            image_hash.update(chunk)
    image_sha256 = image_hash.hexdigest()

    # 校验log中的image_sha256
    if not log_data.get("inputs"):
        return False
    inputs = log_data["inputs"]
    if len(inputs) != 1:
        return False
    if inputs[0].get("image_sha256") != image_sha256:
        return False

    # 校验judge的实际模型字符串
    log_model = log_data.get("model")
    if log_model != judge:
        return False

    # 校验数组长度count
    ratings = judge_data.get("ratings", [])
    evidence = judge_data.get("evidence", [])
    if len(ratings) != count or len(evidence) != count:
        return False

    # 校验ratings取值范围
    for r in ratings:
        if r not in [0, 0.5, 1, None]:
            return False

    # 校验原始返回与判断相同（简单比较）
    if not isinstance(log_data.get("raw"), dict):
        return False
    raw_choices = log_data["raw"].get("choices", [])
    if len(raw_choices) != 1:
        return False
    raw_content = raw_choices[0].get("message", {}).get("content", "")
    judge_content = judge_data.get("raw", "").get("content", "")
    if raw_content != judge_content:
        return False

    return True
