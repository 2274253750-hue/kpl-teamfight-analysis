def pictures(tsv):
    with open(tsv, 'r', encoding='utf-8') as f:
        header = f.readline().strip()
        for line in f:
            parts = line.strip().split('\t')
            if len(parts) >= 2:
                path = parts[0]
                yield path
