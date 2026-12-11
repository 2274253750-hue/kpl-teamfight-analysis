import re

def identify_sheet(filepath):
    pattern = r'(?:^|\/|\\)(\d{2})(?:\/|\\)(V[1-7])'
    match = re.search(pattern, filepath)
    if not match:
        raise ValueError("无法匹配片号和V项")
    sheet_id, v_item = match.groups()
    return sheet_id, v_item
