from qwen_experiment.narrow_pool import narrow

def break_ties(pool):
    if not pool:
        return pool
    try:
        pool = narrow(pool, 'M', False)
        if pool is None:
            return None
        pool = narrow(pool, 'method', False)
        if pool is None:
            return None
        pool = narrow(pool, 'cost', True)
        if pool is None:
            return None
    except:
        return None
    return pool
