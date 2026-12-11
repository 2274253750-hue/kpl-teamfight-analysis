import kpl_lab.apply_existing
import kpl_lab.append_verified

def apply_point(rows, p):
    if p is None or 'model_request_ids' not in p or not isinstance(p['model_request_ids'], list) or len(p['model_request_ids']) != 2 or p['model_request_ids'][0] == p['model_request_ids'][1] or 'source' not in p or p['model_request_ids'][0] == p['source'] or p['model_request_ids'][1] == p['source']:
        return False
    for row in rows:
        if row['t'] == p['t']:
            return kpl_lab.apply_existing.apply_existing(row, p)
    return kpl_lab.append_verified.append_verified(rows, p)
