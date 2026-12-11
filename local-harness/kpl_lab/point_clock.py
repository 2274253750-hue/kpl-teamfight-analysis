import kpl_lab.verified_time


def point_clock(ocr, h4, h8):
    clock_words = ocr.get('clock_words')
    if not clock_words or len(clock_words) != 1:
        return None
    clock_word = clock_words[0]
    verified_time = kpl_lab.verified_time.verified_time(h4.get('clock'), h8.get('clock'), clock_word)
    return verified_time
