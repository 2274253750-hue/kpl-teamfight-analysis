import re
import math

def matched_value(text_a, text_b, num_a, num_b):
    if isinstance(text_a, str) and isinstance(text_b, str):
        text_a = text_a.strip()
        text_b = text_b.strip()
        if text_a != text_b:
            return None
        pattern = r'^[+-]?(\d+\.?\d*|\.\d+)([eE][+-]?\d+)?$'
        if not re.fullmatch(pattern, text_a):
            return None
        if 'k' not in text_a.lower() and 'K' not in text_a.lower():
            return None
        # 仅处理正数
        if text_a.lower().startswith(('+', '-')):
            return None
        # 移除 k/K 并转换为数值
        num_str = text_a.rstrip('kK').rstrip('K').rstrip('k')
        if not num_str:
            return None
        try:
            val = float(num_str)
        except ValueError:
            return None
        if val <= 0:
            return None
        # 验证是否与传入的 num_a、num_b 严格相等
        if not (isinstance(num_a, (int, float)) and isinstance(num_b, (int, float))):
            return None
        if abs(num_a - val) > 1e-9 or abs(num_b - val) > 1e-9:
            return None
        return val
    return None
