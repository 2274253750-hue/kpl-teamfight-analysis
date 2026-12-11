from local_harness import Registry
from kpl_lab.judge import rate
import json
from pathlib import Path

def compare(model, n, label, jpeg, observation_file, out_dir):
    with open(Path(__file__).resolve().parents[2]/'_work/grading/cards.json', encoding='utf-8-sig') as f:
        cards = json.load(f)
    check_opportunities = cards[n]['film_opportunities'][label]
    
    with open(observation_file, encoding='utf-8') as f:
        observation = f.read()
    
    criteria = []
    for check in check_opportunities:
        # 构造 criteria: 检查机会 + 盲读文本（截断至450字）
        text = observation[:450] if len(observation) > 450 else observation
        criteria.append(f"{check}\n{text}")
    
    r = Registry()
    r.add_tool('check', 'check pixels', {'type': 'object'}, rate)
    result = r.invoke('check', dict(model=model, criteria=criteria, frames=[str(jpeg)], log_dir=str(out_dir)))
    return result
