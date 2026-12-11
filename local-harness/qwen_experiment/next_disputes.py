def next_disputes(rows, claimed):
    # 使用六元组作为唯一标识，构建已声明集合
    claimed_set = set(claimed)
    
    # 用于存储结果行的列表
    result = []
    
    # 遍历原始行，按六元组构造key并判断是否未被声明
    for row in rows:
        key = (row['config'], row['size'], row['mode'], row['n'], row['item'], row['opportunity'])
        if key not in claimed_set and row['n'] in ['01','02','03','07','08','09']:
            result.append(row)
            claimed_set.add(key)    
    # 按片号（n字段）排序，保持同片内顺序稳定（即按原始顺序）
    result.sort(key=lambda x: int(x['n']))
    
    return result
