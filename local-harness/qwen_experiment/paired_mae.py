def paired_mae(rows):
    valid_rows = []
    for row in rows:
        if row.get('truth_k') in ['None', '', None] or \
           row.get('last_k') in ['None', '', None] or \
           row.get('linear_k') in ['None', '', None]:
            continue
        try:
            truth_k = float(row['truth_k'])
            last_k = float(row['last_k'])
            linear_k = float(row['linear_k'])
        except ValueError:
            continue
        valid_rows.append((truth_k, last_k, linear_k))

    if len(valid_rows) == 0:
        return len(valid_rows), None, None

    mae_last_k = sum(abs(t - l) for t, l, _ in valid_rows) / len(valid_rows)
    mae_linear_k = sum(abs(t - l) for t, _, l in valid_rows) / len(valid_rows)

    return len(valid_rows), mae_last_k, mae_linear_k
