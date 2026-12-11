def reconcile_marks(a, b):
    if len(a) != len(b):
        raise ValueError("Lengths of ratings lists must be equal")
    
    for i in range(len(a)):
        if a[i] not in [0, 0.5, 1, None] or b[i] not in [0, 0.5, 1, None]:
            raise ValueError("Invalid rating value. Must be 0, 0.5, 1, or None")
    
    consensus = []
    pending = []
    
    for i in range(len(a)):
        if a[i] is not None and b[i] is not None and a[i] == b[i]:
            consensus.append(a[i])
        else:
            pending.append(i)
    
    return (consensus, pending)
