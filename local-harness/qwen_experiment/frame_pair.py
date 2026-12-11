import os
from qwen_experiment.collect_source import collect
from qwen_experiment.source_arm import run_arm

def pair(size, mode, n, region):
    dir_path = f"qwen_experiment/pairs/{size}/{mode}/{n}/{region}"
    os.makedirs(dir_path, exist_ok=True)
    
    evidence, duration, calls = collect(n, region, dir_path)
    
    config1 = 'discover_' + region
    config2 = 'supplied_' + region
    
    run_arm(size, mode, n, config1, evidence)
    run_arm(size, mode, n, config2, evidence)
    
    # 保存检索次数和耗时
    with open(os.path.join(dir_path, "metrics.json"), "w") as f:
        import json
        metrics = {
            "calls": calls,
            "duration": duration,
            "closed": 0  # 关闭0到本格
        }
        json.dump(metrics, f)
