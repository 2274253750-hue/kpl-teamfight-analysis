import re

def blocks(text):
    pattern = r'^(.*?)\n?(?:\r?\n)?'
    return re.split(pattern, text, flags=re.DOTALL | re.MULTILINE)
