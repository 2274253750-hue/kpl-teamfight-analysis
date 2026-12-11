def value_at(points, sha, side):
    values = []
    for point in points:
        if point['sha256'] == sha:
            values.append(point['gold'][side])
    
    if not values:
        return None
    
    if len(set(values)) > 1:
        raise ValueError(f"Conflict for sha256={sha} at side={side}: values={values}")
    
    return values[0]
