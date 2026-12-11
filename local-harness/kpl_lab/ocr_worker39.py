import sys
from pathlib import Path
import json
import hashlib
from rapidocr_onnxruntime import RapidOCR

if __name__ == '__main__':
    path = Path(sys.argv[1]).resolve()
    if not path.exists():
        sys.exit(1)
    rows, elapsed = RapidOCR()(str(path))
    result = {
        "rows": rows,
        "elapsed": elapsed,
        "sha256": hashlib.sha256(path.read_bytes()).hexdigest()
    }
    print(json.dumps(result, ensure_ascii=False))
