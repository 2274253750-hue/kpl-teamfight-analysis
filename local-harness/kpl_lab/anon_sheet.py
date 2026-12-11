import sys
from local_harness import Registry, load_plugin

r = Registry()
load_plugin('kpl_lab/sheet.py', r)
result = r.invoke('sheet', dict(paths=sys.argv[3:], out_path=sys.argv[1], width=int(sys.argv[2])))
