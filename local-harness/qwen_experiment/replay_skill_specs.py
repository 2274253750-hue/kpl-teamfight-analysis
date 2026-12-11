import json

def specs(prefix):
    specs = []
    with open("experiment_bootstrap/1543.conditions.jsonl", "r", encoding="utf-8") as f:
        for line in f:
            item = json.loads(line.strip())
            config_name = item["config_name"]
            skill_paths = item["skill_paths"]
            specs.append([prefix + config_name, *skill_paths])
    return specs
