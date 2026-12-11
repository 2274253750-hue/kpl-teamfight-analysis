# qwen_experiment/minimal_select_minimap_02.py

from local_harness import Registry

def load():
    """必须的入口：注册函数或返回可调用的 schema"""
    r = Registry()
    r.add_schema('minimal_select_minimap', {
        "name": "minimal_select_minimap",
        "description": "Minimal select minimap plugin for testing",
        "arguments": {
            "size": {"type": "str", "description": "模型档位，如 '4' 或 '8'"},
            "mode": {"type": "str", "description": "模式，如 'default'"},
            "n": {"type": "int", "description": "序列号"},
            "config": {"type": "dict", "description": "配置参数"},
            "evidence": {"type": "str", "description": "证据路径"},
            "skills": {"type": "list", "description": "技能列表，可选"}
        },
        "returns": {
            "result1": {"type": "str", "description": "第一阶段结果"},
            "result2": {"type": "str", "description": "第二阶段结果"}
        }
    })
    return r

# 仅用于测试的 mock 函数，模拟原始 run_arm 的行为
def run_arm(size, mode, n, config, evidence, skills=None):
    if skills is None:
        skills = []
    # 模拟返回结果
    result1 = f"[{size}] 模型渲染成功 - {mode}模式 - #{n}"
    result2 = f"[{mode}] 绘图完成 - 技能: {skills}"
    return result1, result2

# 注册并返回 schema
if __name__ == "__main__":
    r = Registry()
    r.add_schema('minimal_select_minimap', {
        "name": "minimal_select_minimap",
        "description": "Minimal select minimap plugin for testing",
        "arguments": {
            "size": {"type": "str", "description": "模型档位，如 '4' 或 '8'"},
            "mode": {"type": "str", "description": "模式，如 'default'"},
            "n": {"type": "int", "description": "序列号"},
            "config": {"type": "dict", "description": "配置参数"},
            "evidence": {"type": "str", "description": "证据路径"},
            "skills": {"type": "list", "description": "技能列表，可选"}
        },
        "returns": {
            "result1": {"type": "str", "description": "第一阶段结果"},
            "result2": {"type": "str", "description": "第二阶段结果"}
        }
    })
    # 可选：导出为全局，方便测试
    globals()['run_arm'] = run_arm
    # 打印 schema 验证
    print(r.schemas())
