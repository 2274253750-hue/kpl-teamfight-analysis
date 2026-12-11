# kpl_lab/score_times.py

def get_score_times(times_list, c):
    # 保留原始时间点
    result = sorted(set(times_list))
    
    # 新增：对每个 roster 计算修正后的时间点并加入结果集
    for r in c['rosters']:
        adjusted_time = (r['t'] - c['start']) * c['speed']
        result.append(adjusted_time)
    
    # 返回升序排列的独立秒数列表
    return sorted(set(result))
