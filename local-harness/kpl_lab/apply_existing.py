def apply_existing(row, point):
    if row['t'] != point['t'] or row['clock'] != point['clock']:
        return False
    from kpl_lab.fill_pair import fill_pair
    result = fill_pair(row['gold'], point['gold'])
    if result != row['gold']:
        row['gold'] = result
        return True
    return False
