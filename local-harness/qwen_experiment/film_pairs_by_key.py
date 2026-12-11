def paired_rows(coverage_path, a_by_key, b_by_key):
    with open(coverage_path, 'r') as f:
        rows = [line.strip().split('\t') for line in f.readlines()]

    result = []
    # 跳过第一行（表头），从第二行开始处理，最多24行
    for i, row in enumerate(rows[1:]):  # rows[1:] 即第2行到第25行（索引1~24），共24行
        size, mode, n = row[0], row[1], row[2]
        a_play = row[3] == 'True'
        a_reason, a_id = row[4], row[5]
        b_play = row[6] == 'True'
        b_reason, b_id = row[7], row[8]
        both_play = row[9] == 'True'

        # 只有两边都成片时才查 V
        if both_play:
            v_a = a_by_key.get((size, mode, n))
            v_b = b_by_key.get((size, mode, n))
            result.append({
                'size': size,
                'mode': mode,
                'n': n,
                'a_play': a_play,
                'b_play': b_play,
                'v_a': v_a,
                'v_b': v_b
            })
        else:
            # 不成片则不查 V，但保留其他字段
            result.append({
                'size': size,
                'mode': mode,
                'n': n,
                'a_play': a_play,
                'b_play': b_play,
                'v_a': None,  # 或可选值，但根据你的描述“不查”，这里设为 None
                'v_b': None
            })

    return result
