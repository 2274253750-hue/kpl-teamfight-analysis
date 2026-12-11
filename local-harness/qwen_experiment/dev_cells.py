def cells():
    size = ['4', '8']
    mode = ['guided', 'auto']
    n = ['01', '02', '03', '07', '08', '09']
    region = ['top_quarter', 'minimap']
    for s in size:
        for m in mode:
            for n_val in n:
                for r in region:
                    yield (s, m, n_val, r)
