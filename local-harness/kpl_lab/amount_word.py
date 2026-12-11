import re

def amount_word(text):
    match = re.search(r'(\d+\.?\d*)\s*[kK]', text)
    if match:
        return match.group(0)
    elif '遮挡' in text or '待取' in text:
        return text
    else:
        return None
