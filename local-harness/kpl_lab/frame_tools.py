import json
import os
import shutil
from pathlib import Path
import hashlib
from typing import Dict, Any, Optional
from dataclasses import dataclass
from enum import Enum

class Region(Enum):
    full = "full"
    minimap = "minimap"
    top_quarter = "top_quarter"

@dataclass
class FrameInfo:
    path: str
    source_seconds: float
    source: str
    region: str
    sha256: str

def extract(case: int, second: float, region: Region) -> FrameInfo:
    w = Path(__file__).resolve().parents[2]
    cache_dir = Path(__file__).parent / 'cache' / 'frames'
    cache_dir.mkdir(parents=True, exist_ok=True)
    
    c_path = w / '_work' / 'cases' / f'{case:02d}.json'
    with open(c_path, 'r', encoding='utf-8') as f:
        c = json.load(f)
    
    if not (c['start'] <= second <= c['end']):
        raise ValueError(f"时间 {second} 不在视频 {case:02d} 的区间 [{c['start']}, {c['end']}] 内")
    
    source_path = w / '比赛回放选材' / c['source']
    if not source_path.exists():
        raise FileNotFoundError(f"视频源 {source_path} 不存在")
    
    exe = next((w / '_work/btools/imageio_ffmpeg/binaries').glob('ffmpeg*.exe'))
    if not exe.exists():
        raise FileNotFoundError("未找到 FFmpeg 可执行文件")
    
    # 根据 region 设置滤镜
    filters = {
        Region.full: "scale=1280:720",
        Region.minimap: "scale=1280:720,crop=226:226:0:0",
        Region.top_quarter: "scale=1280:720,crop=1280:180:0:0"
    }
    
    filter_str = filters[region]
    
    # 生成输出路径
    output_path = cache_dir / f'{case:02d}_{second:.3f}_{region.value}.jpg'
    
    # 计算 SHA256 用于校验
    sha256 = hashlib.sha256()
    
    # 构建命令
    cmd = [
        str(exe),
        '-nostdin', '-y',
        '-ss', str(second),
        '-i', str(source_path),
        '-vf', filter_str,
        '-frames:v', '1',
        '-q:v', '2',
        str(output_path)
    ]
    
    # 执行命令（简化，实际应使用 subprocess）
    import subprocess
    subprocess.run(cmd, check=True, capture_output=True, text=True)
    
    # 读取并计算 SHA256
    with open(output_path, 'rb') as f:
        sha256.update(f.read())
    
    sha256_hex = sha256.hexdigest()
    
    return FrameInfo(
        path=str(output_path),
        source_seconds=second,
        source=str(source_path),
        region=region.value,
        sha256=sha256_hex
    )

def register(registry):
    from kpl_lab.frame_plugin import handler
    schema = {
        'type': 'object',
        'properties': {
            'case': {'type': 'integer', 'minimum': 1},
            'second': {'type': 'number', 'minimum': 0},
            'region': {
                'type': 'string',
                'enum': ['full', 'minimap', 'top_quarter']
            }
        },
        'required': ['case', 'second', 'region'],
        'additionalProperties': False
    }
    registry.add_tool('extract_frame', '提取原片证据', schema, handler)
