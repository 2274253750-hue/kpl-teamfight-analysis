import re

def extract_clock(words):
    clock_pattern = r'(\d{1,2}:\d{2})'
    clocks = set()
    for word in words:
        matches = re.findall(clock_pattern, word)
        for match in matches:
            clocks.add(match)
    if len(clocks) == 1:
        return next(iter(clocks))
    return None
