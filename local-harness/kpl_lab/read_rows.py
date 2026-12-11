from pathlib import Path
import json

def direct_rows(n):
    root = Path(__file__).resolve().parents[2]
    nn = f'{int(n):02d}.json'
    observations = json.loads((root / '_work/cases' / nn).read_text(encoding='utf-8-sig'))['observations']
    econ_data = json.loads((root / '_work/econ' / nn).read_text(encoding='utf-8-sig'))
    merged = observations + econ_data
    grouped = {}
    for item in merged:
        t = item.get('t')
        if t is None:
            continue
        key = t
        if key not in grouped:
            grouped[key] = []
        grouped[key].append(item)
    result = []
    for t in sorted(grouped.keys()):
        items = grouped[t]
        # 优先取原观察数据的记录，如果存在相同t的经济数据则合并
        # 挑选 t, clock, gold, kills
        # 允许gold为null
        merged_row = {}
        merged_row['t'] = t
        merged_row['clock'] = None
        merged_row['gold'] = None
        merged_row['kills'] = None
        for item in items:
            if item.get('t') == t:
                # 优先取原观察数据
                if 'clock' in item:
                    merged_row['clock'] = item['clock']
                if 'gold' in item:
                    merged_row['gold'] = item['gold']
                if 'kills' in item:
                    merged_row['kills'] = item['kills']
                break
        result.append(merged_row)
    return result
