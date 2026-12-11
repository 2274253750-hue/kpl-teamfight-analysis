from pathlib import Path
import json
from kpl_lab.material import load_case
from qwen_experiment.story_prompt import make_prompt

def revision_prompt(size, mode, n):
    path = Path(f'qwen_experiment/runs/formal2_no_skills/{size}/{mode}/{n}/analysis.json')
    data = json.loads(path.read_text(encoding='utf-8'))
    case = load_case(n, mode, f'qwen3-vl:{size}b-instruct-q4_K_M')
    original_sentence = "复核原稿，根据已收到的画面和时码修正字幕、方法、区域和经济，仍输出同一格式"
    revision_content = original_sentence + " " + json.dumps(data, ensure_ascii=False, separators=(',', ':'))
    prompt = make_prompt(n, mode, f'qwen3-vl:{size}b-instruct-q4_K_M', case, [], revision_content)
    return prompt
