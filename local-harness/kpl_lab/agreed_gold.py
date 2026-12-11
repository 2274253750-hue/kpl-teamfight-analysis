from kpl_lab.k_number import k_number

def agreed_gold(ocr, a, b):
    if ocr is None and a is None and b is None:
        return None
    if ocr is None or a is None or b is None:
        return None
    try:
        k_num_ocr = k_number(ocr)
        k_num_a = k_number(a)
        k_num_b = k_number(b)
        if k_num_ocr == k_num_a == k_num_b:
            return k_num_ocr
    except:
        pass
    return None
