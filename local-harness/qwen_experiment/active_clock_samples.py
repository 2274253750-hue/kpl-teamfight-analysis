def next_times(n):
    c = load_case(n, 'auto', '4b')
    start, end = c['start'], c['end']
    return [start, start + end // 3, start + 2 * end // 3]
