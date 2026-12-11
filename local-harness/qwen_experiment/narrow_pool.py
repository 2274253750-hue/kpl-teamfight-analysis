def narrow(pool, field, minimize=False):
    if len(pool) <= 1:
        return pool
    if any(x.get(field) is None for x in pool):
        return None
    if minimize:
        best_val = min(x[field] for x in pool)
    else:
        best_val = max(x[field] for x in pool)
    return [x for x in pool if x[field] == best_val]
