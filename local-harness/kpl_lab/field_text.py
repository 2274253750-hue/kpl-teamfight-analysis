from kpl_lab.select_texts import select_texts
from kpl_lab.first_amount import first_amount
from kpl_lab.amount_word import amount_word

def field_text(rows, x0, x1, y0, y1):
    # 获取框内文本
    texts = select_texts(rows, x0, x1, y0, y1)
    # 遍历原始 rows 找到第一个匹配的行
    for row in rows:
        x, y, text, _ = row
        if x0 <= x <= x1 and y0 <= y <= y1:
            if amount_word(text):
                return amount_word(text)
    return None
