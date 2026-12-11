def notes(d):
    txt = []
    for row in d.get('rows', []):
        if row and len(row) >= 3:
            x, y = row[0][0], row[0][1]
            text = row[1]
            conf = f"{row[2]:.2f}"
            txt.append(f"({x},{y}) {text} {conf}")
    if not txt:
        txt = ["独立OCR未检测到文字"]
    res = "\n".join(txt)
    if len(res) > 1600:
        res = res[:1600] + "..."  # 截断
    return res
