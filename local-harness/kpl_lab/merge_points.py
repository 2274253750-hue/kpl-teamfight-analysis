from kpl_lab.apply_point import apply_point
from copy import deepcopy

def merge_points(rows, points):
    merged = deepcopy(rows)
    used = []
    for p in points:
        if apply_point(merged, p):
            used.append(p)
    return sorted(merged, key=lambda x: x['t']), used
