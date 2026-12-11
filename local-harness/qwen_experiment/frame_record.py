def frame_record(records, path):
    import re
    import hashlib
    import os

    # Extract timestamp from filename (e.g., frame_14.593.jpg -> 14.593)
    match = re.search(r'frame_(\d+\.?\d*)\.jpg', path)
    if not match:
        raise ValueError(f"Invalid frame filename: {path}")
    timestamp_str = match.group(1)
    try:
        timestamp = float(timestamp_str)
    except ValueError:
        raise ValueError(f"Invalid timestamp in filename: {path}")

    # Find record with matching timestamp (formatted to 3 decimal places)
    matching_record = None
    for record in records:
        ts = record.get("timestamp")
        if ts is None:
            continue
        ts_str = f"{ts:.3f}"
        if float(ts_str) == timestamp:
            matching_record = record
            break

    if matching_record is None:
        raise ValueError(f"No record found with timestamp {timestamp:.3f}")

    # Compute actual SHA256 of the file
    sha256_actual = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(4096), b""):
            sha256_actual.update(chunk)
    sha256_actual = sha256_actual.hexdigest()

    # Check against record's sha256
    if sha256_actual != matching_record["sha256"]:
        raise ValueError(f"SHA256 mismatch: expected {matching_record['sha256']}, got {sha256_actual}")

    return {
        "path": str(path),
        "t": matching_record["timestamp"],
        "sha256": matching_record["sha256"]
    }
