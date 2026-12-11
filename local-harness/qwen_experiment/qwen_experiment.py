# qwen_experiment/qwen_experiment.py

import json
import local_harness
from pathlib import Path
from kpl_lab.story import analyze
from kpl_lab.render_movie import render_movie
from kpl_lab.media_qa import inspect_movie

def run_draft(n, mode, model, case, skills, revision):
    """调用 draft 工具，实际执行分析"""
    r = local_harness.LocalHarness()
    # 注册工具（确保在调用前注册）
    registry = local_harness.Registry()
    registry.add_tool('draft', 'Generate a draft plan', {'type': 'object'}, analyze)
    registry.add_tool('render', 'Render a movie from a plan', {'type': 'object'}, render_movie)
    registry.add_tool('inspect_movie', 'Inspect a movie for quality', {'type': 'object'}, inspect_movie)
    
    # 你的 prompt 构造逻辑保持不变
    raw_path = Path(__file__).parent / 'runs' / 'initial' / ('8' if '8b' in model else '4') / mode / f'{int(n):02d}' / 'raw.txt'
    with open(raw_path, 'r', encoding='utf-8') as f:
        raw_text = f.read()
    
    case_json = json.dumps({
        'question': case['question'],
        'teams': case['teams'],
        'observations': case['observations']
    }, ensure_ascii=False)
    
    skill_texts = []
    for skill in skills:
        s = local_harness.load_skill(skill)
        skill_texts.append(s)
    
    prompt = f"【原始视频转录】\n{raw_text}\n\n【共享观测】\n{case_json}\n\n【技能原文】\n" + "\n".join(skill_texts) + "\n\n【修订要求】\n" + str(revision)
    
    # 加载生产请求模板
    production_request = (Path(__file__).resolve().parents[1]/'experiment_bootstrap'/'production.request.txt').read_text(encoding='utf-8')
    prompt += '\n' + production_request

    # 调用 draft 工具
    result = r.invoke('draft', {
        'n': n,
        'mode': mode,
        'model': model,
        'case': case,
        'skills': skills,
        'revision': revision
    })

    return {
        'prompt': prompt,
        'result': result
    }

# 允许外部调用，用于测试
if __name__ == "__main__":
    # 用于命令行测试的入口（你可移除，如果不需要）
    import sys
    if len(sys.argv) != 7:
        print("Usage: python -m qwen_experiment <n> <mode> <model> <case> <skills> <revision>")
        sys.exit(1)

    n, mode, model, case_str, skills_str, revision_str = sys.argv[1:]
    case = json.loads(case_str)
    skills = skills_str.split(',') if skills_str else []
    revision = json.loads(revision_str) if revision_str else {}

    result = run_draft(n, mode, model, case, skills, revision)
    print(json.dumps(result, ensure_ascii=False))
