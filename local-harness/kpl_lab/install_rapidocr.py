import os
import subprocess
import sys
from pathlib import Path

def install():
    target_dir = Path(__file__).resolve().parent / 'ocr_vendor'
    target_dir.mkdir(parents=True, exist_ok=True)
    result = subprocess.run([
        sys.executable, '-m', 'pip', 'install',
        '--disable-pip-version-check', '--no-input',
        '--target', str(target_dir), 'rapidocr-onnxruntime==1.4.4'
    ], check=True)
    return str(target_dir)

def register(r):
    r.add_tool('install_rapidocr', '局部安装OCR', {'type': 'object'}, install)
