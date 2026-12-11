import sys
import json

results = []
for path in sys.argv[1:]:
    with open(path, 'r', encoding='utf-8-sig') as f:
        obj = json.load(f)
        if obj is not None:
            results.append(obj)

results.sort(key=lambda x: x['t'])

print(json.dumps(results, ensure_ascii=False))
