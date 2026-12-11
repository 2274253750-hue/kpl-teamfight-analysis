def located(d):
    from kpl_lab.one_row import one_row
    rows = d.get('rows', [])
    return [one_row(row) for row in rows]
