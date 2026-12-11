from qwen_experiment.source_variant import apply
from qwen_experiment.baseline_v1 import run_render

def run_arm(size, mode, n, config, evidence):
    # 调用 apply，参数顺序为 size, mode, n, config, evidence, []
    result1 = apply(size, mode, n, config, evidence, [])
    # 调用 run_render，参数顺序为 size, mode, n, config, []
    result2 = run_render(size, mode, n, config, [])
    return result1, result2
