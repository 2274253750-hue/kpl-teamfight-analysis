def fill_pair(old_values, new_values):
    result = [None, None]
    if old_values is not None:
        for i in range(2):
            if old_values[i] is not None:
                result[i] = old_values[i]
            else:
                if new_values is not None and new_values[i] is not None:
                    result[i] = new_values[i]
    return result
