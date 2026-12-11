def select_texts(rows, xlo, xhi, ylo, yhi):
    """
    从 rows 中选择左上角落在矩形范围内的原始文字。
    
    参数:
        rows: 列表，每个元素是四元组 (x, y, text, confidence)
        xlo, xhi: x 坐标范围的左边界和右边界
        ylo, yhi: y 坐标范围的左边界和右边界（注意：y 增加方向向下，但坐标以左上为零）
    
    返回:
        包含符合条件文字的列表，每个元素是原始文本字符串。
    """
    selected_texts = []
    for row in rows:
        x, y, text, confidence = row
        # 判断左上角是否在矩形范围内
        if xlo <= x <= xhi and ylo <= y <= yhi:
            selected_texts.append(text)
    
    return selected_texts
