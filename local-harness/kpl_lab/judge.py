from kpl_lab.judge_vision import ask_images
import json
import os

def rate(model, criteria, frames, log_dir):
    prompt = f"按顺序对以下{len(criteria)}项检查机会评分（0/0.5/1/null）：\n" + "\n".join(f"{i+1}. {c}" for i, c in enumerate(criteria))
    raw = ask_images(model, prompt + ' 仅依据画面可见证据评分；无法核验null；证据错0、部分0.5、齐全1；回答ratings及evidence数组，注明对应帧时码。', frames, str(log_dir))
    obj = json.loads(raw)
    if len(obj["ratings"]) != len(criteria):
        raise ValueError("评分数量不匹配检查项")
    if any(r not in [0, 0.5, 1, None] for r in obj["ratings"]):
        raise ValueError("评分值非法")
    if len(obj["evidence"]) != len(criteria):
        raise ValueError("证据数量不匹配检查项")
    os.makedirs(log_dir, exist_ok=True)
    with open(os.path.join(log_dir, "judgement.json"), "w") as f:
        json.dump(obj, f, indent=2)
    return obj
