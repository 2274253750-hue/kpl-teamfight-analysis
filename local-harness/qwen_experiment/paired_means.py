def paired_means(rows):
    mean_v_a = 0
    mean_v_b = 0
    count = 0
    for row in rows:
        a_play = row['a_play']
        b_play = row['b_play']
        v_a = row['v_a']
        v_b = row['v_b']
        if v_a is None or v_b is None:
            continue
        if a_play and b_play:  # 相同覆盖单元
            mean_v_a += v_a
            mean_v_b += v_b
            count += 1
    if count == 0:
        return (None, None)
    return (mean_v_a / count, mean_v_b / count)
