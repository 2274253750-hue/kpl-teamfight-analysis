import json
import local_harness
from pathlib import Path

def make_prompt(n, mode, model, case, skills, revision):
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
    
    return prompt + '\n' + (Path(__file__).resolve().parents[1]/'experiment_bootstrap'/'production.request.txt').read_text(encoding='utf-8')
