def wanted(case, card, label):
    t0 = max(0, (case['start'] - case['start']) * case['speed'])  # 起点
    t1 = max(0, (card['phase'][1] - case['start']) * case['speed'] - 0.04)
    t2 = max(0, (card['phase'][1] - case['start']) * case['speed'] + 0.04)
    t3 = max(0, (case['end'] - case['start']) * case['speed'] + 1)
    times = [t0, t1, t2, t3]
    if label == 'V2':
        times.extend((row['t'] - case['start']) * case['speed'] 
                     for row in case['rosters'] 
                     if row['t'] >= case['start'])
    return sorted(set(times))
