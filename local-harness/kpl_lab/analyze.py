import json
from local_harness import *
from kpl_lab.material import load_case
from kpl_lab.vision import ask_images
def analyze(n, mode, model, skills, images, log_dir, revision=None):
    c = load_case(n, mode, model)
    prompt = c['input_text']
    for skill in skills:
        prompt += load_skill(skill)
    prompt += "只输出json，method,reason,steps,caption均为字符串，stages列表每行t是给定的源片秒数、note和result为字符串。"
    prompt += json.dumps(c['observations']) + " " + c['question']
    if revision:
        prompt += " " + revision
    raw = ask_images(model, prompt, [c['image']] + images, str(log_dir))
    result = json.loads(raw)
    with open(f"{log_dir}/analysis.json", "w") as f:
        json.dump(result, f)
    return result
