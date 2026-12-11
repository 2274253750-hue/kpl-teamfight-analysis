import sys
from local_harness import Registry
from local_harness import load_plugin

if __name__ == '__main__':
    movie = sys.argv[1]
    qadir = sys.argv[2]
    seconds = list(map(float, sys.argv[3:]))
    import os
    os.makedirs(qadir, exist_ok=True)
    r = Registry(); load_plugin('kpl_lab/plugins.py', r)
    result = r.invoke('inspect_movie', dict(path=movie, log_dir=qadir, seconds=seconds))
    print(result)
