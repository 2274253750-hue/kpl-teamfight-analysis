from pathlib import Path
import json

def checked_reader(folder, sha):
    folder = Path(folder)
    log_path = folder / "log.json"
    reading_path = folder / "reading.json"
    
    with log_path.open(encoding="utf-8-sig") as f:
        raw_log = json.load(f)
    
    with reading_path.open(encoding="utf-8-sig") as f:
        reading_text = f.read()
    
    # 提取实际日志中的内容
    raw = raw_log
    raw_id = raw.get("raw", {}).get("id", "")
    model = raw.get("model", "")
    raw_choices = raw.get("raw", {}).get("choices", [])
    if not raw_choices:
        raise ValueError("No choices in raw data")
    
    actual_content = raw_choices[0].get("message", {}).get("content", "")
    
    # 解析 reading.json
    try:
        parsed_reading = json.loads(reading_text)
    except json.JSONDecodeError:
        raise ValueError("Invalid JSON in reading.json")
    
    # 提取图像 SHA256 并忽略大小写比较
    actual_image_sha256 = raw.get("inputs", [{}])[0].get("image_sha256", "")
    expected_image_sha256 = sha
    if actual_image_sha256.lower() != expected_image_sha256.lower():
        raise ValueError(f"Image SHA mismatch: expected {expected_image_sha256}, got {actual_image_sha256}")
    
    # 检查解析值是否匹配
    try:
        parsed_content = json.loads(actual_content)
    except json.JSONDecodeError:
        raise ValueError("Invalid JSON in raw.choices[0].message.content")
    
    if parsed_reading != parsed_content:
        raise ValueError(f"reading.json content != raw.choices[0].message.content:\nreading: {parsed_reading}\nraw: {parsed_content}")
    
    return {
        "reading": parsed_reading,
        "id": raw_id,
        "model": model
    }
