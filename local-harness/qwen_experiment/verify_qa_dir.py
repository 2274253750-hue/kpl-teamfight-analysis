import os
import json
from pathlib import Path
from qwen_experiment.movie_hash_pairs import sha256_file

def verify_qa_dir(qa_dir):
    qa_path = Path(qa_dir) / "qa.json"
    if not qa_path.exists():
        return (0, 0, [])
    
    with open(qa_path, "r", encoding="utf-8") as f:
        records = json.load(f)
    
    matched = 0
    missing_files = []
    for record in records:
        ts = record["timestamp"]
        sha256 = record["sha256"]
        expected_file = f"frame_{ts:.3f}.jpg"
        file_path = qa_path.parent / expected_file
        
        if not file_path.exists():
            missing_files.append(expected_file)
            continue
        
        computed_sha = sha256_file(file_path)
        if computed_sha == sha256:
            matched += 1
        else:
            missing_files.append(expected_file)
    
    return (len(records), matched, missing_files)
