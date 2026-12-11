import hashlib
import json
from pathlib import Path
from PIL import Image

def attest(original, altered, dest):
    sha1_orig = hashlib.sha256(Path(original).read_bytes()).hexdigest()
    sha1_altered = hashlib.sha256(Path(altered).read_bytes()).hexdigest()
    width_orig, height_orig = Image.open(original).size
    width_altered, height_altered = Image.open(altered).size
    json_data = {
        "original_sha256": sha1_orig,
        "altered_sha256": sha1_altered,
        "original_size": (width_orig, height_orig),
        "altered_size": (width_altered, height_altered)
    }
    with open(dest, "w", encoding="utf-8") as f:
        json.dump(json_data, f)
    return json_data
