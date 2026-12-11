import json
from typing import List, Dict, Any

def probe_dir(folder: str) -> List[Dict[str, Any]]:
    import qwen_experiment.frame_probe
    import qwen_experiment.layout_overlap
    
    # 读取 qa.json
    qa_file = folder + "/qa.json"
    with open(qa_file, "r", encoding="utf-8") as f:
        qa_list = [line.strip() for line in f.readlines() if line.strip()]
        qa_data = [json.loads(line) for line in qa_list]
    
    # 获取布局区域
    layout = qwen_experiment.layout_overlap.layout_overlap()
    subtitle_area, chart_area, map_area, bottom_gap, right_gap = layout
    
    result = []
    
    for item in qa_data:
        timestamp = item.get("timestamp")
        expected_sha256 = item.get("sha256")
        expected_width = item.get("width")
        expected_height = item.get("height")
        
        # 构造帧文件名
        frame_name = f"frame_{timestamp:.3f}.jpg"
        frame_path = f"{folder}/{frame_name}"
        
        # 检查文件是否存在
        try:
            with open(frame_path, "rb") as f:
                content = f.read()
        except FileNotFoundError:
            raise FileNotFoundError(f"Frame file not found: {frame_path}")
        
        # 用注册工具探查帧
        probe_result = qwen_experiment.frame_probe.frame_probe(frame_path)
        actual_sha256, actual_width, actual_height, gap_bottom, gap_right = probe_result
        
        # 校验哈希和宽高
        if actual_sha256 != expected_sha256:
            raise ValueError(f"SHA256 mismatch for frame at {timestamp}: expected {expected_sha256}, got {actual_sha256}")
        if actual_width != expected_width:
            raise ValueError(f"Width mismatch for frame at {timestamp}: expected {expected_width}, got {actual_width}")
        if actual_height != expected_height:
            raise ValueError(f"Height mismatch for frame at {timestamp}: expected {expected_height}, got {actual_height}")
        
        # 构造结果字典
        result_item = {
            "timestamp": timestamp,
            "path": frame_path,
            "sha256": actual_sha256,
            "width": actual_width,
            "height": actual_height,
            "gap_bottom": gap_bottom,
            "gap_right": gap_right,
            "subtitle_area": subtitle_area,
            "chart_area": chart_area,
            "map_area": map_area,
            "bottom_gap": bottom_gap,
            "right_gap": right_gap
        }
        result.append(result_item)
    
    return result
