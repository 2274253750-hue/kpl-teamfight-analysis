import os
import json
from typing import Tuple, Any, Dict, Optional
from qwen_experiment.collect_source import collect
from qwen_experiment.source_arm import run_arm


def pair(size: str, mode: str, n: str, region: str) -> Dict[str, Any]:
    """
    本地实验工具：执行单元测试并记录指标。
    参数：size（4/8）、mode（guided/auto）、n（01-09）、region（top_quarter/minimap）
    输出：metrics.json 包含 calls, duration, closed
    """
    dir_path = f"qwen_experiment/pairs/{size}/{mode}/{n}/{region}"
    os.makedirs(dir_path, exist_ok=True)
    
    evidence, duration, calls = collect(n, region, dir_path)
    
    config1 = 'discover_' + region
    config2 = 'supplied_' + region
    
    run_arm(size, mode, n, config1, evidence)
    run_arm(size, mode, n, config2, evidence)
    
    # 保存检索次数和耗时
    metrics = {
        "calls": calls,
        "duration": duration,
        "closed": 0  # 关闭0到本格
    }
    with open(os.path.join(dir_path, "metrics.json"), "w") as f:
        json.dump(metrics, f)
    
    return {
        "status": "completed",
        "metrics_path": os.path.join(dir_path, "metrics.json"),
        "params": {
            "size": size,
            "mode": mode,
            "n": n,
            "region": region
        }
    }


def register(registry):
    registry.add_tool(
        name="local_harness_run",
        description="在本地环境中执行指定实验单元并记录指标，无需人工编排。",
        parameters={
            "type": "object",
            "properties": {
                "size": {
                    "type": "string",
                    "enum": ["4", "8"],
                    "description": "实验规模，可选 4 或 8"
                },
                "mode": {
                    "type": "string",
                    "enum": ["guided", "auto"],
                    "description": "执行模式，可选 guided 或 auto"
                },
                "n": {
                    "type": "string",
                    "enum": ["01", "02", "03", "07", "08", "09"],
                    "description": "实验编号，从 01 到 09"
                },
                "region": {
                    "type": "string",
                    "enum": ["top_quarter", "minimap"],
                    "description": "实验区域，可选 top_quarter 或 minimap"
                }
            },
            "required": ["size", "mode", "n", "region"],
            "additionalProperties": False,
        },
        handler=pair,
    )
