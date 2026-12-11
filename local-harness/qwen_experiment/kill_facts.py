def facts(left_start, right_start, left_before, right_before, left_end, right_end):
    end_left = left_end
    end_right = right_end
    final_equal = end_left == end_right
    delta_equal = (left_end - left_start) == (right_end - right_start)
    lead_before = left_before - right_before
    lead_end = left_end - right_end
    lead_change = lead_end - lead_before
    return {
        'end_left': end_left,
        'end_right': end_right,
        'final_equal': final_equal,
        'delta_equal': delta_equal,
        'lead_before': lead_before,
        'lead_end': lead_end,
        'lead_change': lead_change
    }
