def append_verified(rows, extra):
    if not extra.get('clock') or not isinstance(extra.get('gold'), (list, tuple)) or len(extra.get('gold', [])) == 0:
        return False
    
    t = extra['t']
    clock = extra['clock']
    gold = extra['gold']
    source = extra.get('source', None)
    sha256 = extra.get('sha256', None)
    
    # 确保 gold 是可迭代且至少有一个真实数值
    if not isinstance(gold, (list, tuple)) or len(gold) == 0:
        return False
    
    # 筛选真实数值（排除 bool）
    valid_gold = [x for x in gold if type(x) in (int, float)]
    if not valid_gold:
        return False
    
    # 检查是否已有相同 t 的行
    for row in rows:
        if row.get('t') == t:
            return False  # 跳过，走专用合并路径
    
    # 追加新行，只追加 t, clock, gold, source, sha256，且必须包含 kills=[None,None]
    rows.append({
        't': t,
        'clock': clock,
        'gold': gold,
        'source': source,
        'sha256': sha256,
        'kills': [None, None]
    })
    
    return True
