def score_deltas(deltas):
    scored_pairs = len(deltas)
    wins = sum(1 for d in deltas if d > 0)
    ties = sum(1 for d in deltas if d == 0)
    losses = sum(1 for d in deltas if d < 0)
    mean_delta = sum(deltas) / scored_pairs if scored_pairs > 0 else None
    return {
        'scored_pairs': scored_pairs,
        'wins': wins,
        'ties': ties,
        'losses': losses,
        'mean_delta': mean_delta
    }
