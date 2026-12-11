import json
import os

def unique_frames(folder):
    seen = set()
    result = []
    for filename in sorted(os.listdir(folder)):
        if filename.endswith('.json'):
            filepath = os.path.join(folder, filename)
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.loads(json.loads(f.read()))
            frames = data.get('frames', [])
            for frame in frames:
                sha256 = frame.get('sha256')
                if sha256 not in seen:
                    seen.add(sha256)
                    result.append(frame)
    return result
