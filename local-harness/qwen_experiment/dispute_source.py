from pathlib import Path
import hashlib

def source_for(card):
    from qwen_experiment.dispute_source_path import source_path
    result = []
    for row in card['source_evidence']:
        path = source_path(row['path'])
        sha256_hash = hashlib.sha256()
        with path.open('rb') as f:
            sha256_hash.update(f.read())
        result.append({
            'path': str(path),
            'sha256': sha256_hash.hexdigest(),
            't': row.get('t', 0),  # Use the row's own 't' from input, not hardcoded 0
            'clock': row.get('clock', 0),
            'evidence': row.get('evidence', None)
        })
    return result
