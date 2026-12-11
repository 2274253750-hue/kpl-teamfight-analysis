def intersection_area(a, b):
    left1, top1, right1, bottom1 = a
    left2, top2, right2, bottom2 = b
    overlap_left = max(left1, left2)
    overlap_top = max(top1, top2)
    overlap_right = min(right1, right2)
    overlap_bottom = min(bottom1, bottom2)
    if overlap_right <= overlap_left or overlap_bottom <= overlap_top:
        return 0
    return (overlap_right - overlap_left) * (overlap_bottom - overlap_top)
