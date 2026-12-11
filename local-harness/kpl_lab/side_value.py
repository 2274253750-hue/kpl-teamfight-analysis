from kpl_lab.typed_k import typed_k
from kpl_lab.agreed_gold import agreed_gold

def side_value(side, ocr, h4, h8):
    k = ocr.get(side)
    k4 = h4.get(side+'_k')
    k8 = h8.get(side+'_k')
    if k4 is not None:
        k4 = typed_k(k4)
    if k8 is not None:
        k8 = typed_k(k8)
    return agreed_gold(k, k4, k8)
