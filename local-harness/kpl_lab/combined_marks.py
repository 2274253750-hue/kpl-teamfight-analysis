from kpl_lab.clock_ok import clock_ok
from kpl_lab.count_side import count_side

def combined_marks(v4, v8, ocr, point, snap):
    if not clock_ok(v4, v8, ocr, point, snap):
        return None
    return {
        't': snap['t'],
        'sec': snap['sec'],
        'clock': snap['clock'],
        'left': count_side('left', 0, v4, v8, ocr, point, snap),
        'right': count_side('right', 1, v4, v8, ocr, point, snap)
    }
