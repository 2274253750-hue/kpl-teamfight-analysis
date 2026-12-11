from kpl_lab.agreed_gold import agreed_gold
from kpl_lab.adjudicate_amount import adjudicate_amount

def count_side(side, index, v4, v8, ocr, point, snap):
    a = agreed_gold(ocr.get(side), v4.get(side), v8.get(side))
    b = point['gold'][index]
    c = snap['gold'][index]
    return {'actual': a, 'source': b, 'expected': c, 'mark': adjudicate_amount(a, b, c)}
