import json
import sys
from kpl_lab.evidence_times import times
from local_harness import Registry, load_plugin

r = Registry()
load_plugin('kpl_lab/frame_tools.py', r)

n = sys.argv[1]
region = sys.argv[2]
out = sys.argv[3]

rows = [json.loads(r.invoke('extract_frame', dict(case=int(n), second=t, region=region))) for t in times(n)]

with open(f"{out}/evidence.json", "w", encoding="utf-8") as f:
    json.dump(rows, f, ensure_ascii=False, indent=2)
