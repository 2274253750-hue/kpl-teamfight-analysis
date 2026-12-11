def record_by_hash(records, hexdigest):
    for record in records:
        if record['sha256'] == hexdigest:
            return record
    raise ValueError("No record found with matching hash")
