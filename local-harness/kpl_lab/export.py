import sys
from pathlib import Path
import json

from kpl_lab.material import load_case
from kpl_lab.read_rows import direct_rows

from local_harness import Registry, load_plugin

def main():
    size, mode, n, config = sys.argv[1:5]
    base = Path(__file__).parent / 'runs' / config / size / mode / n
    with open(base / 'analysis.json', 'r', encoding='utf-8') as f:
        analysis = json.load(f)
    c = load_case(n, mode, f'qwen3-vl:{size}b-instruct-q4_K_M')
    economic = direct_rows(n)
    r = Registry()
    load_plugin(Path(__file__).with_name('plugins.py'), r)
    r.invoke('render', {
        'c': c,
        'economic': economic,
        'analysis': analysis,
        'out_path': str(base / 'movie.mp4')
    })

if __name__ == '__main__':
    main()
