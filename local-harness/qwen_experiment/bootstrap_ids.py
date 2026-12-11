import os
import re

def bootstrap_ids(folder):
    pattern = r"(\d+)\.prompt\.txt"
    matches = []
    for filename in os.listdir(folder):
        if os.path.isfile(os.path.join(folder, filename)) and re.fullmatch(pattern, filename):
            match = re.fullmatch(pattern, filename)
            matches.append(match.group(1))
    return sorted(matches, key=int)
