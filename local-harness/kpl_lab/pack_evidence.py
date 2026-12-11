def pack(t, clock, left, right, source, sha256, ids):
    return {
        't': t,
        'clock': clock,
        'gold': [left, right],
        'source': source,
        'sha256': sha256,
        'model_request_ids': ids
    }
