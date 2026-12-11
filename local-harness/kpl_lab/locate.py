import pathlib
import json

def locate(qa_dir, target_seconds):
    # 读取 qa.json
    qa_path = pathlib.Path(qa_dir) / 'qa.json'
    with open(qa_path, 'r') as f:
        qa_list = json.load(f)
    
    # 找到每个 target_seconds 对应的最接近 timestamp
    closest_timestamps = []
    for t in target_seconds:
        min_diff = float('inf')
        closest_ts = None
        for qa in qa_list:
            diff = abs(qa['timestamp'] - t)
            if diff < min_diff:
                min_diff = diff
                closest_ts = qa['timestamp']
        closest_timestamps.append(closest_ts)
    
    # 去重并排序
    unique_timestamps = sorted(set(closest_timestamps))
    
    # 校验文件存在并收集路径
    result_paths = []
    for ts in unique_timestamps:
        frame_path = str(qa_dir) + '/frame_' + f"{ts:.3f}.jpg"
        if pathlib.Path(frame_path).exists():
            result_paths.append(frame_path)
        else:
            # 可选：如果不存在，可以报错或跳过
            # 这里选择跳过（不报错）
            raise FileNotFoundError(frame_path)
    
    return result_paths
