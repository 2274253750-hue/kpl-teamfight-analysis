# kpl_lab/flat_text.py
def clean(value):
    if isinstance(value, str):
        return value.replace('\r\n', ' ').replace('\r', ' ').replace('\n', ' ')
    elif isinstance(value, list):
        return [clean(item) for item in value]
    elif isinstance(value, dict):
        return {key: clean(value) for key, value in value.items()}
    elif isinstance(value, (int, float)):
        return value
    else:
        return value
