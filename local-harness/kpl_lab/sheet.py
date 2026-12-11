import os
import hashlib
from PIL import Image
import json

def sheet(paths, out_path, width=960):
    os.makedirs(out_path, exist_ok=True)
    images = []
    meta = []
    for path in paths:
        if not os.path.exists(path):
            raise FileNotFoundError(f"Image not found: {path}")
        img = Image.open(path).convert('RGB')
        sha256 = hashlib.sha256(open(path, 'rb').read()).hexdigest()
        orig_size = (img.width, img.height)
        img.thumbnail((width, width * img.height // img.width), Image.Resampling.LANCZOS)
        images.append(img)
        meta.append({
            'sha256': sha256,
            'original_size': orig_size,
            'bbox': (0, 0, img.width, img.height)
        })
    
    if not images:
        raise ValueError("No valid images to combine")
    
    # Vertical stack
    total_height = sum(img.height for img in images)
    result = Image.new('RGB', (width, total_height))
    y = 0
    for img in images:
        result.paste(img, (0, y))
        y += img.height
    
    out_path = os.path.join(out_path, "combined.jpg")
    result.save(out_path, 'JPEG', quality=93)
    
    # Save metadata
    meta_json = os.path.splitext(out_path)[0] + ".json"
    with open(meta_json, 'w') as f:
        json.dump(meta, f, indent=2)
    
    return out_path


def register(r):
    r.add_tool('sheet', 'Combine observed frames', {'type': 'object'}, sheet)
