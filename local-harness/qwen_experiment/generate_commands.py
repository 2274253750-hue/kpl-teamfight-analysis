# generate_commands.py
import json

# 定义参数
models = ['4b', '8b']
modes = ['guided', 'auto']
ns = ['01', '02', '03', '07', '08', '09']

# 生成所有 24 组
commands = []
for model in models:
    for mode in modes:
        for n in ns:
            # 假设 case 和 skills 需要动态传入，这里用占位符
            case = {"question": "default_question", "teams": [], "observations": []}
            skills = []
            revision = {}

            # 生成 JSON 字符串
            case_json = json.dumps(case, ensure_ascii=False)
            skills_str = ','.join(skills)
            revision_str = json.dumps(revision)

            # 构建命令
            cmd = [
                f"python -m qwen_experiment {n} {mode} {model} '{case_json}' '{skills_str}' '{revision_str}'"
            ]
            commands.append(cmd)

# 输出命令（可写入文件或直接打印）
for i, cmd in enumerate(commands, 1):
    print(f"[{i}] {' '.join(cmd)}")

# 可选：输出为文件
with open("generate_commands.txt", "w", encoding="utf-8") as f:
    for cmd in commands:
        f.write(" ".join(cmd) + "\n")
