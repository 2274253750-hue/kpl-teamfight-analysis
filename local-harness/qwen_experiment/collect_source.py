import subprocess
import os
import time
import json

def collect(n, region, dest):
    # 确保 dest 目录存在
    if not os.path.exists(dest):
        raise FileNotFoundError(f"Destination directory {dest} does not exist.")
    
    start_time = time.time()
    
    # 执行 CLI 命令
    cmd = ["python", "-m", "kpl_lab.frames_cli", str(n), region, dest]
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
    except subprocess.CalledProcessError as e:
        raise RuntimeError(f"CLI command failed: {e.stderr}")
    
    end_time = time.time()
    duration = end_time - start_time
    
    # 构造 manifest 路径（假设 manifest 与 evidence.json 同目录）
    manifest_path = os.path.join(dest, "evidence.json")
    
    # 读取 evidence.json 获取工具调用次数
    evidence_path = os.path.join(dest, "evidence.json")
    if not os.path.exists(evidence_path):
        raise FileNotFoundError(f"Generated evidence file {evidence_path} not found.")
    
    with open(evidence_path, 'r', encoding='utf-8') as f:
        evidence_data = json.load(f)
    
    # 假设 evidence.json 包含一个 "tool_calls" 字段（或类似结构）
    # 实际结构需根据真实数据调整，这里提供通用模式
    tool_call_count = len(evidence_data)
    
    return manifest_path, duration, tool_call_count
