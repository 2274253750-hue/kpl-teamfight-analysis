def inspect_fields(rows, height):
    o = 0
    result = []
    while o < height:
        clock_words = select_texts(rows, 200, 503, o + 10, o + 56)
        left = field_text(rows, 0, 249, o + 55, o + 100)
        right = field_text(rows, 250, 503, o + 55, o + 100)
        result.append({'clock_words': clock_words, 'left': left, 'right': right})
        o += 284
    return result
