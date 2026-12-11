def read_catalog(path):
    with open(path, encoding='utf-8') as f:
        lines = f.readlines()
    
    # 首4行是警告、标题、表头“指标”、表头“解释”，不计入指标
    # 从第5行开始读取，交替是原名、原文解释
    # 注意：原文解释可能包含换行符，需保持原样
    catalog = []
    i = 4  # 跳过前4行
    while i < len(lines):
        if not lines[i].strip():
            i += 1
            continue
        # 原名是第i行，解释是第i+1行
        label = lines[i].strip()
        definition = lines[i + 1].strip() if i + 1 < len(lines) else ""
        if definition:  # 仅当解释非空时才加入
            catalog.append((label, definition))
        i += 2  # 跳到下一对
    return catalog
