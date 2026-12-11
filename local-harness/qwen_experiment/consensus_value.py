def score(row):
    if len(row) != 4:
        return None
    id_val, judge4, judge8, status = row
    if status == 'Consensus':
        try:
            j4 = float(judge4)
            j8 = float(judge8)
            if j4 == j8 and j4 in [0.0, 0.5, 1.0]:
                return j4
        except ValueError:
            return None
    elif status in ['Pending', 'null', '']:
        return None
    else:
        return None
