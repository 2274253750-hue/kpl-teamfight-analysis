from qwen_experiment.source_arm import run_arm
import json

# 配置名（从未用过）
config1 = "bootstrap_966_real"
config2 = "bootstrap_966_cache"

# 共享真实清单 —— 保持原路径字符串（你必须传入字符串）
manifest_path = "experiment_bootstrap/999.01.manifest.json"
with open(manifest_path, 'r', encoding='utf-8') as f:
    manifest = json.load(f)  # 不改这个，它仍是 dict

# 实际取帧的配置 —— 传入字符串路径
run_arm(size='4', mode='auto', n='01', config=config1, evidence=manifest_path)

# 缓存帧的配置 —— 同样传入字符串路径
run_arm(size='4', mode='auto', n='01', config=config2, evidence=manifest_path)
