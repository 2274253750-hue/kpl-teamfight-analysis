import statistics

def group_value(groups):
    if len(groups) != 4:
        return None
    if any(v is None for v in groups):
        return None
    return statistics.mean(groups)
