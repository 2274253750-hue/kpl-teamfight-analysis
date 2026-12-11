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
    from kpl_lab.merge_points import merge_points
    points = json.loads(Path(sys.argv[5]).read_text(encoding='utf-8-sig'))
    rows = direct_rows(n)
    economic, used = merge_points(rows, points)
    with open(base / 'base' / 'inputs_trace.json', 'w', encoding='utf-8') as f:
        json.dump({
            'used': used,
            'considered': points,
            'baseline_rows': len(rows),
            'render_rows': len(economic)
        }, f, indent=2, ensure_ascii=False)
        f.write('\n')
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
