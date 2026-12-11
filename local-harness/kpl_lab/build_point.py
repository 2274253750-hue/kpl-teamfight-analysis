from kpl_lab.point_clock import point_clock
from kpl_lab.side_value import side_value
from kpl_lab.pack_evidence import pack

def build_point(row, h4, h8, ocr, ids):
    clock = point_clock(ocr, h4, h8)
    if clock is None:
        return None
    left = side_value('left', ocr, h4, h8)
    right = side_value('right', ocr, h4, h8)
    if left is None and right is None:
        return None
    return pack(row['source_seconds'], clock, left, right, row['source'], row['sha256'], ids)
