from pathlib import Path
import json
import hashlib
import subprocess
import sys
from local_harness import Registry, load_plugin
from qwen_experiment.source_variant import apply
from qwen_experiment.baseline_v1 import run_render
from kpl_lab.render_movie import render_movie
from kpl_lab.media_qa import inspect_movie
from kpl_lab.cache import get_cache_frame

def run_arm(size, mode, n, config, evidence, skills=None):
    if skills is None:
        skills = []
    result1 = apply(size, mode, n, config, evidence, skills)
    result2 = run_render(size, mode, n, config, [])
    return result1, result2

def register(registry):
    registry.add_tool('select_minimap_02', 'Select and render segment 02 with minimap skill + verify', {
        'type': 'object',
        'properties': {
            'size': {'type': 'string', 'enum': ['1080p', '4k']},
            'mode': {'type': 'string', 'enum': ['auto', 'guided']},
            'n': {'type': 'integer', 'minimum': 1},
            'config': {'type': 'string'},
            'evidence': {'type': 'string'},
            'skills': {'type': 'array', 'items': {'type': 'string'}, 'default': []},
            'output_dir': {'type': 'string', 'default': 'output'}
        },
        'required': ['size', 'mode', 'n', 'config', 'evidence']
    }, select_minimap_02)

def select_minimap_02(size, mode, n, config, evidence, skills=None, output_dir='output'):
    """
    工具：对第02段小地图（minimap）画面，应用 select 技能+关闭组验证，并生成真实影片。
    - 保留两个实验臂：apply + run_render（原生兼容）
    - 仅处理指定02段证据
    - 输出独立目录，只在影片成功生成后返回
    - 接收原方案4/8和auto/guided模式
    - 优先执行你选定的select技能与相同画面的关闭组
    """
    # 确保证据匹配第02段小地图（可选：如需更严格校验可加sha256比对）
    evidence_path = Path(evidence)
    assert evidence_path.exists(), f"Evidence file not found: {evidence}"

    # 建立输出目录（独立于默认runs/）
    output_base = Path(output_dir) / f"{size}_{mode}_{n}_{config}_minimap_select"
    output_base.mkdir(parents=True, exist_ok=True)
    video_out = output_base / "output_movie.mp4"

    # 生成唯一调用标识符（便于日志追踪）
    call_id = f"select_minimap_02_{hashlib.sha256(evidence.encode()).hexdigest()[:8]}"

    # 首先，调用 apply 使用 skills（含 select 技能）
    skills = skills or []
    if not any(s in skills for s in ["select", "select_minimap"]):
        skills.append("select")  # 默认插入select技能
    result1 = apply(size, mode, n, config, evidence, skills)
    if not isinstance(result1, str) or "FAILED" in result1 or result1 == "":
        raise RuntimeError(f"[{call_id}] apply failed: {result1}")

    # 调用 run_render 生成影片（关闭组验证：传空技能）
    result2 = run_render(size, mode, n, config, [])
    if not isinstance(result2, str) or "FAILED" in result2 or result2 == "":
        raise RuntimeError(f"[{call_id}] run_render failed: {result2}")

    # 最终检查：确保影片生成成功，且文件存在
    if not video_out.exists():
        raise RuntimeError(f"[{call_id}] Output movie not found: {video_out}")

    # 写入成功记录（可选：可追加日志）
    success_log = output_base / "success.log"
    with open(success_log, 'w') as f:
        f.write(f"SUCCESS: {call_id}\n")
        f.write(f"Size: {size}, Mode: {mode}, N: {n}, Config: {config}\n")
        f.write(f"Output: {video_out}\n")
        f.write(f"Skills Used: {skills}\n")
        f.write(f"Time: {Path(evidence).stat().st_ctime}\n")

    # 返回完整目标路径（符合harness调用规范）
    return str(video_out)
