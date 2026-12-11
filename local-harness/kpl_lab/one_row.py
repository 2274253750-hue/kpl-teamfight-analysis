def one_row(row):
    box, text, confidence = row
    x, y = box[0]
    return (x, y, text, confidence)
