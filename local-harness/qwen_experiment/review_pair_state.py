def review_pair_state(case_dir):
    try:
        r1 = qwen_experiment.verified_review.verified_review(case_dir, '4')
        r2 = qwen_experiment.verified_review.verified_review(case_dir, '8')
    except:
        raise
    if r1['request_id'] == r2['request_id']:
        return {'reviews': [r1, r2], 'state': 'pending'}
    if r1['rating'] == r2['rating']:
        return {'reviews': [r1, r2], 'state': 'needs_evidence_check'}
    return {'reviews': [r1, r2], 'state': 'pending'}
