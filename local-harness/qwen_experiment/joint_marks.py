def joint(pa, pb):
    from qwen_experiment.tsv_read_pairs import read_pairs
    from qwen_experiment.consensus_value import score
    A = read_pairs(pa)
    B = read_pairs(pb)
    union_ids = sorted(set(A.keys()) | set(B.keys()))
    result = []
    for id in union_ids:
        a_scores = score(A.get(id, [])) if id in A else None
        b_scores = score(B.get(id, [])) if id in B else None
        result.append((id, a_scores, b_scores))
    return result
