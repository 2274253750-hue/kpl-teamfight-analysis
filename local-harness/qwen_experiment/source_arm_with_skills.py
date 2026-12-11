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

# 保留原函数兼容性（可选：如需与原 run_arm 共存）
# def run_arm_original(size, mode, n, config, evidence):
#     return run_arm(size, mode, n, config, evidence, [])
