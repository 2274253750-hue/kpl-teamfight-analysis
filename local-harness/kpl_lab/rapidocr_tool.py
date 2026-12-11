import subprocess
import json
from pathlib import Path

def transcribe(image_path):
    result = subprocess.run([
        'py', '-3.9', '-X', 'utf8',
        str(Path(__file__).with_name('ocr_worker39.py')),
        str(Path(image_path).resolve())
    ], check=True, capture_output=True, encoding='utf-8')
    # 从stdout最末行解析JSON
    lines = result.stdout.strip().split('\n')
    last_line = lines[-1]
    return json.loads(last_line)

def register(r):
    r.add_tool('rapidocr', '局部识别', {'type': 'object'}, transcribe)
