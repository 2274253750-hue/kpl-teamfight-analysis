def focused_times(rows):
    result = []
    for row in rows:
        if row["gold"][0] is None or row["gold"][1] is None:
            missing = []
            if row["gold"][0] is None:
                missing.append(0)
            if row["gold"][1] is None:
                missing.append(1)
            result.append({"t": row["t"], "clock": row["clock"], "missing": missing})
    return result
