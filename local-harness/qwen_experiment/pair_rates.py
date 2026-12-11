def rates(planned, both_play, scored_pairs):
    film_pair_coverage = None
    score_coverage_among_pairs = None
    
    if planned == 0:
        film_pair_coverage = None
    else:
        film_pair_coverage = both_play / planned
    
    if both_play == 0:
        score_coverage_among_pairs = None
    else:
        score_coverage_among_pairs = scored_pairs / both_play
    
    return {
        'film_pair_coverage': film_pair_coverage,
        'score_coverage_among_pairs': score_coverage_among_pairs
    }
