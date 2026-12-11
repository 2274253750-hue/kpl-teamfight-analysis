def item_score(opportunities, ratings, weight):
    if len(opportunities) != len(ratings) or len(opportunities) == 0:
        return None
    for r in ratings:
        if r not in [0, 0.5, 1]:
            return None
    return weight * sum(ratings) / len(opportunities)
