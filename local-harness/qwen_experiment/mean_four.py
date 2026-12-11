def final_mean(group_summaries):
    if len(group_summaries) != 4 or any(s is None for s in group_summaries):
        return None
    return sum(group_summaries) / 4.0
