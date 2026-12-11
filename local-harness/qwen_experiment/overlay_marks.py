def overlay_marks(original, approved):
    if not isinstance(original, list):
        raise TypeError("original must be a list")
    if not isinstance(approved, dict):
        raise TypeError("approved must be a dictionary")

    # 验证所有 approved 键为整型编号
    for key in approved:
        if not isinstance(key, int):
            raise TypeError(f"approved key must be integer, got {type(key).__name__}: {key}")
        if key <= 0:
            raise ValueError(f"approved key must be positive integer, got {key}")

    # 验证所有 approved 值为浮点数或整数（兼容0.5, 1, etc.）
    for key, val in approved.items():
        if not isinstance(val, (int, float)) or val < 0 or val > 1 or (val != 0 and val != 0.5 and val != 1):
            raise ValueError(f"approved value must be 0/0.5/1, got {val} for key {key}")

    # 创建新列表，不修改原列表
    new_marks = original.copy()

    # 遍历 approved，仅在 original 中为 None 的位置填入
    for key, val in approved.items():
        idx = key - 1  # 假设机会编号从1开始，列表索引从0开始
        if idx < 0 or idx >= len(new_marks):
            raise IndexError(f"机会编号 {key} 超出范围，列表长度为 {len(new_marks)}")
        if new_marks[idx] is not None:
            raise ValueError(f"机会 {key} 已有已定分 {new_marks[idx]}，不可覆盖")
        new_marks[idx] = val

    return new_marks
