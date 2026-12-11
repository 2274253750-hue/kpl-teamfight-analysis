def ocr_excerpt(rows, limit):
    if not rows:
        return ""
    text = " ".join(row[1] for row in rows)
    return text[:limit] if len(text) > limit else text
