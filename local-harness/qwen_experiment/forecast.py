def forecast(history, target_t):
    # 过滤并排序
    valid_history = [(t, k) for t, k in history if k is not None and t < target_t]
    if not valid_history:
        return {'last': None, 'linear': None, 'age_seconds': None}
    
    valid_history.sort(key=lambda x: x[0])
    t_list, k_list = zip(*valid_history) if valid_history else ([], [])
    
    # 最近读数沿用（last）
    last_t, last_k = valid_history[-1]
    last = last_k
    
    # linear 需至少两个点
    if len(valid_history) < 2:
        linear = None
    else:
        # 最小可估速度窗：最后两个不同时间点
        t1, t2 = t_list[-2], t_list[-1]  # 确保 t1 < t2
        k1, k2 = k_list[-2], k_list[-1]
        # 平均速度
        dt = t2 - t1
        if dt <= 0:
            linear = None  # 不合理，但按规则返回None
        else:
            avg_speed = (k2 - k1) / dt
            linear = k2 + avg_speed * (target_t - t2)
    
    # age_seconds
    if valid_history:
        age_seconds = target_t - valid_history[-1][0]
    else:
        age_seconds = None
    
    return {'last': last, 'linear': linear, 'age_seconds': age_seconds}
