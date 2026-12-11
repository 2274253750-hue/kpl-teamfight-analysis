from qwen_experiment.score_deltas import score_deltas

def join_group(rows):
    scored_pairs = 0
    for row in rows:
        if row['a_play'] and row['b_play'] and row['v_a'] is not None and row['v_b'] is not None:
            scored_pairs += 1
    deltas = []
    for row in rows:
        if row['a_play'] and row['b_play'] and row['v_a'] is not None and row['v_b'] is not None:
            deltas.append(row['v_b'] - row['v_a'])
    result = score_deltas(deltas)
    result['planned'] = len(rows)
    result['a_play'] = sum(1 for row in rows if row['a_play'])
    result['b_play'] = sum(1 for row in rows if row['b_play'])
    result['both_play'] = sum(1 for row in rows if row['a_play'] and row['b_play'])
    result['scored_pairs'] = scored_pairs
    return result
