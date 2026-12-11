def clock_ok(v4, v8, ocr, point, snap):
    from kpl_lab.extract_clock import extract_clock
    from kpl_lab.verified_time import verified_time
    a = verified_time(v4.get('clock'), v8.get('clock'), extract_clock(ocr['clock_words']))
    return a is not None and a == point['clock'] == snap['clock'] and point['t'] == snap['t']
