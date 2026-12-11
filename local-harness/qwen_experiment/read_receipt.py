import json

def read_receipt(path):
    with open(path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    raw = data.get('raw', {})
    id = raw.get('id', None)
    inputs = data.get('inputs', [])
    if not inputs:
        return None, None
    elapsed_seconds = inputs[0].get('elapsed_seconds', None)
    return id, elapsed_seconds
