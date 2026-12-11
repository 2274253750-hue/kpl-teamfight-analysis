import hashlib
import re
from kpl_lab.match_read import matched_value
from pathlib import Path

def reconcile(row, first, second):
    path = Path(row['path'])
    sha256_calc = hashlib.sha256(path.read_bytes()).hexdigest()
    if sha256_calc != row['sha256']:
        raise ValueError("SHA256 mismatch")
    
    clock_str = row.get('clock', '')
    clock = None
    if clock_str:
        clock_match = re.fullmatch(r'\d{1,2}:\d{1,2}', clock_str)
        if clock_match:
            clock = clock_str
    
    if clock is None:
        gold = [None, None]
    else:
        gold = []
        for side in ['left', 'right']:
            val = matched_value(first.get(side + '_text'), second.get(side + '_text'), first.get(side + '_k'), second.get(side + '_k'))
            gold.append(val)
        gold = gold
    
    return {
        't': row['source_seconds'],
        'clock': clock,
        'gold': gold,
        'source': row['source'],
        'sha256': row['sha256']
    }
