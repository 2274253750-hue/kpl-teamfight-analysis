import json
from qwen_experiment.ocr_excerpt import ocr_excerpt
import os
import hashlib

def read_cached_ocr(frame, cache_dir, limit):
    sha256 = frame['sha256']
    cache_file = os.path.join(cache_dir, sha256 + '.json')
    if not os.path.exists(cache_file):
        raise FileNotFoundError(f"OCR cache not found: {cache_file}")
    with open(cache_file, 'r', encoding='utf-8') as f:
        ocr = json.load(f)
    if ocr['sha256'] != sha256:
        raise ValueError(f"SHA256 mismatch: expected {sha256}, got {ocr['sha256']}")
    return ocr_excerpt(ocr['rows'], limit)
