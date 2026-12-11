import json
from pathlib import Path
import kpl_lab.material

def times(n):
    c = kpl_lab.material.load_case(n, 'auto', '4b')
    w = Path(__file__).resolve().parents[2]
    card = json.loads((w / '_work/grading/cards.json').read_text(encoding='utf-8-sig'))[f'{int(n):02d}']
    phase = card['phase']
    times_list = []
    
    for t in phase:
        time_val = (t - c['start']) * c['speed']
        # Add valid neighbors within 0.04 range
        for neighbor in [time_val - 0.04, time_val + 0.04]:
            if neighbor >= 0 and neighbor <= (c['end'] - c['start']) * c['speed']:
                times_list.append(neighbor)
        # Add the actual time
        times_list.append(time_val)
    
    # Add end time + 1s
    times_list.append((c['end'] - c['start']) * c['speed'] + 1.0)
    
    # Add snapshot times
    for snapshot in card['snapshots']:
        times_list.append(snapshot['sec'])
    
    # Return sorted distinct seconds
    from kpl_lab.roster_times import get_score_times; return get_score_times(times_list, c)
