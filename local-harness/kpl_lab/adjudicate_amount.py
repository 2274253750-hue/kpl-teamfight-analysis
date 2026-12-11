def adjudicate_amount(film, source, expected):
    # 检查输入是否为数值（排除 bool, NaN, 无穷等）
    def is_valid_number(x):
        return type(x) in (int, float) and not (isinstance(x, float) and (x != x or x == float('inf') or x == float('-inf')))

    if not is_valid_number(film) or not is_valid_number(source) or not is_valid_number(expected):
        return None

    if source != expected:
        return None

    # 严格执行：成片显示等于源值返回1，明确不同则返回0
    if film == source:
        return 1
    else:
        return 0
