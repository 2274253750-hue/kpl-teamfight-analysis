def typed_k(x):
    if type(x) in (int, float):
        return f"{x}k"
    return None
