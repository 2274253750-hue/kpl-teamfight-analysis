import re

def verified_time(a, b, ocr):
    # 仅当 a 是字符串、且与 b 和 ocr 完全相同时，才进行格式校验
    if not isinstance(a, str) or a != b or a != ocr:
        return None
    
    # 严格格式：1–2位分钟（00–59），冒号，00–59秒
    # 正则：匹配 m:ss，其中 m 是 1–2位数字（0–59），s 是 00–59
    # 注意：分钟可以是 1 位（如 "8:05"）或 2 位（如 "10:17"）
    pattern = r'^([0-5]?[0-9]):([0-5][0-9])$'
    if re.fullmatch(pattern, a):
        return a
    else:
        return None
