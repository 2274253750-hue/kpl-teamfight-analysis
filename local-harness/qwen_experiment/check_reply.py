import json

def same_response(directory, judge_data):
    with open(f"{directory}/log.json", encoding="utf-8") as f:
        data = json.load(f)
    if len(data["raw"]["choices"]) == 0:
        return False
    choice = data["raw"]["choices"][0]
    if choice["finish_reason"] != "stop":
        return False
    try:
        content = json.loads(choice["message"]["content"])
        return content == judge_data
    except json.JSONDecodeError:
        return False
