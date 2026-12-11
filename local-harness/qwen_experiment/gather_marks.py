from qwen_experiment import marks_for
def gather(base, ops):
    result = {}
    for key, value in ops.items():
        if not value:
            continue
        sheet_path = base / key / "sheet"
        marks = marks_for.marks_for(sheet_path, len(value))
        if marks:
            result[key] = marks
    return result
