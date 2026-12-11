# qwen_experiment/__main__.py
from qwen_experiment.qwen_experiment import run_draft

if __name__ == "__main__":
    import sys
    import json

    if len(sys.argv) != 7:
        print("Usage: python -m qwen_experiment <n> <mode> <model> <case> <skills> <revision>")
        sys.exit(1)

    n, mode, model, case, skills, revision = sys.argv[1:]
    case = json.loads(case)  # 你原代码中 case 是 dict，这里假设输入为 json 字符串
    skills = skills.split(',') if skills else []
    revision = json.loads(revision) if revision else {}

    result = run_draft(n, mode, model, case, skills, revision)
    print(json.dumps(result, ensure_ascii=False))
