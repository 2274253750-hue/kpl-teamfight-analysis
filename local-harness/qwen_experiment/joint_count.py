def summarize_joint(rows):
    all_count = len(rows)
    a_count = sum(1 for r in rows if r[1] is not None)
    b_count = sum(1 for r in rows if r[2] is not None)
    both_count = sum(1 for r in rows if r[1] is not None and r[2] is not None)
    
    better = 0
    equal = 0
    worse = 0
    diff_list = []
    
    for r in rows:
        a, b = r[1], r[2]
        if a is not None and b is not None:
            diff = b - a
            if diff > 0:
                better += 1
                diff_list.append(diff)
            elif diff < 0:
                worse += 1
                diff_list.append(diff)
            else:
                equal += 1
    
    return {
        'all_count': all_count,
        'a_count': a_count,
        'b_count': b_count,
        'both_count': both_count,
        'better': better,
        'equal': equal,
        'worse': worse,
        'diff_list': diff_list
    }
