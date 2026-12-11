from kpl_lab.econ_targets import econ_targets

def economic_seconds(card):
    """
    从 econ_targets(card) 返回的每个 dict 中提取 'sec' 字段，
    只保留非 None 的值，去重后排序返回。
    
    注意：不进行任何秒数相加，仅提取、去重、排序。
    """
    targets = econ_targets(card)
    seconds = []
    for target in targets:
        sec = target.get('sec')
        if sec is not None:
            seconds.append(sec)
    # 去重并排序
    unique_seconds = sorted(set(seconds))
    return unique_seconds
