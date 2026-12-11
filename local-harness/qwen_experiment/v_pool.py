def v_pool(totals):
    if not totals:
        return []
    # 过滤出非None的V值并求最大值，若无非None值则返回空列表
    v_values = [t['V'] for t in totals if t['V'] is not None]
    if not v_values:
        return []
    max_v = max(v_values)
    return [t for t in totals if t['V'] is not None and abs(t['V'] - max_v) <= 0.5]
