from kpl_lab.material import load_case

def times(n):
    rows = load_case(n, 'auto', '4b')['observations']
    t_values = []
    for row in rows:
        if 't' in row:
            t_values.append(row['t'])
    # 保序去重
    unique_t = sorted(set(t_values))
    return [unique_t[0], unique_t[len(unique_t)//2], unique_t[-1]]
