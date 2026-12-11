# minimal_render_arm.py
from qwen_experiment.source_variant import apply
from qwen_experiment.baseline_v1 import run_render

def run_arm(size, mode, n, config, evidence, skills=None):
    """
    调用 apply 和 run_render，其中 apply 接受 skills 参数。
    skills 可选：若未传入或为 None，则使用空列表。
    与原始 run_arm 保持兼容，仅替换硬编码空列表。
    """
    if skills is None:
        skills = []
    result1 = apply(size, mode, n, config, evidence, skills)
    result2 = run_render(size, mode, n, config, [])
    return result1, result2

def register(registry):
    """注册工具，供 harness 调用"""
    registry.add_tool(
        'render_arm',
        '真实调用本地模型 + 渲染器，生成视频帧/动画',
        {'type': 'object'},
        run_arm
    )
