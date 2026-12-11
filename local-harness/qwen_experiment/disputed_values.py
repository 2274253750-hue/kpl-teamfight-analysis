def disputed_values(criteria, first, second):
    result = []
    for i, (c, a, x, b, y) in enumerate(zip(criteria, first['ratings'], first['evidence'], second['ratings'], second['evidence']), 1):
        if a is None or b is None or a != b:
            result.append((i, c, a, x, b, y))
    return result
