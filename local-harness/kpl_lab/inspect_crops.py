import sys
import json
from local_harness import Registry, load_plugin
from pathlib import Path

mode, out, *files = sys.argv[1:]
r = Registry()
load_plugin('kpl_lab/panels.py', r)

rows = []
for image in files:
    res = r.invoke('inspect_panel', dict(image=image, mode=mode, log_dir=out))
    row = json.loads(res)
    rows.append(row)

with open(Path(out) / 'panels.json', 'w') as f:
    json.dump(rows, f, indent=2)

for row in rows:
    print(row[0])
