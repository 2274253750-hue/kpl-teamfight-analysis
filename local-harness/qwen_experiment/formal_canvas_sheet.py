import os
import json
from pathlib import Path
import shutil

# Import required modules for the workflow
from kpl_lab.media_input import media_inputs
from kpl_lab.material import load_case
from qwen_experiment.prepare_canvas import prepare
from qwen_experiment.same_canvas_pair import make_pair

# Import the registry and plugin loader for media_inputs
from local_harness import Registry, load_plugin

def sheets(size, mode, n, frames_dir, out_dir):
    # 读取 qa.json
    qa_json_path = os.path.join(frames_dir, "qa.json")
    with open(qa_json_path, 'r') as f:
        qa_data = json.load(f)
    
    # 提取所有 frame 文件路径，按 timestamp 排序
    timestamps = [item["timestamp"] for item in qa_data]
    frame_paths = [os.path.join(frames_dir, f"frame_{timestamp:.3f}.jpg") for timestamp in timestamps]
    
    # 合图
    media_inputs_result = media_inputs(frame_paths, out_dir)
    if not isinstance(media_inputs_result, list):
        media_inputs_result = [media_inputs_result]
    
    # 调用 prepare 生成看/不看两个 PNG
    watch_png, text_png = prepare(media_inputs_result[0], out_dir)
    
    # 调用 kpl_lab.material.load_case
    kpl_lab.material.load_case(n, mode, f'qwen3-vl:{size}b-instruct-q4_K_M')
    
    # 返回结果（可选，如需后续处理）
    return watch_png, text_png
