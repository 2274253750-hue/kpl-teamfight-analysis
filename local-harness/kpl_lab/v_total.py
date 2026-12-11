from kpl_lab.value import item_score

def v_total(ops, marks):
    rows = {}
    pending = []
    weights = {'V1': 18, 'V2': 7, 'V3': 22, 'V4': 18, 'V5': 15, 'V6': 12, 'V7': 8}
    
    if not ops.get('V2'):
        weights['V1'] = 25
    
    for k, w in weights.items():
        if k == 'V2' and not ops.get('V2'):
            rows[k] = None
            continue
        rows[k] = item_score(ops[k], marks.get(k, []), w)
        if rows[k] is None:
            pending.append(k)
    
    total = None if pending else sum(v for v in rows.values() if v is not None)
    
    return rows, total, pending
