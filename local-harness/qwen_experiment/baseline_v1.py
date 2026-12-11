# qwen_experiment.py
import sys
from pathlib import Path
import json

from kpl_lab.material import load_case
from kpl_lab.read_rows import direct_rows
from kpl_lab.vision import ask_images
from local_harness import Registry, load_plugin

def run_draft(size, mode, n, config, skill_paths):
    base = Path(__file__).parent / 'runs' / config / size / mode / n
    base.mkdir(parents=True, exist_ok=True)
    
    r = Registry()
    plugins_path = Path(__file__).with_name('plugins.py')
    if plugins_path.exists():
        load_plugin(plugins_path, r)
    
    model = f'qwen3-vl:{size}b-instruct-q4_K_M'
    result = r.invoke('draft', {
        'n': n,
        'mode': mode,
        'model': model,
        'skills': skill_paths,
        'images': [],
        'log_dir': str(base),
        'revision': None
    })
    
    analysis_path = base / 'analysis.json'
    with open(analysis_path, 'w', encoding='utf-8') as f:
        json.dump(json.loads(result), f, indent=2, ensure_ascii=False)
    
    print(f"Analysis saved to {analysis_path}")

def run_render(size, mode, n, config, skill_paths):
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

def run_ask_images(size, mode, n, config, skill_paths):
    model = f'qwen3-vl:{size}b-instruct-q4_K_M'
    c = load_case(n, mode, model)
    r = Registry()
    r.add_tool('ask_images', 'Submit local vision request', {'type': 'object'}, ask_images)
    log_dir = Path(__file__).parent / 'runs' / 'initial' / size / mode / n
    log_dir.mkdir(parents=True, exist_ok=True)
    result = r.invoke('ask_images', dict(model=model, prompt=c['input_text'], images=[c['image']], log_path=str(log_dir)))
    with open(log_dir / 'raw.txt', 'w', encoding='utf-8') as f:
        f.write(result)

def main():
    size, mode, n, config = sys.argv[1:5]
    skill_paths = sys.argv[5:] if len(sys.argv) > 5 else []
    
    # 生成四组×六段的正式无增强基线执行入口
    tasks = [
        ("draft", run_draft, (size, mode, n, config, skill_paths)),
        ("render", run_render, (size, mode, n, config, skill_paths)),
        ("ask_images", run_ask_images, (size, mode, n, config, skill_paths)),
    ]
    
    # 为每组任务生成6段入口
    for idx in range(4):
        for task_type, func, args in tasks:
            # 生成第idx+1组的第1-6段
            for seg in range(1, 7):
                cmd = f"python -m qwen_experiment {size} {mode} {n} {config} {' '.join(skill_paths)}" if len(skill_paths) > 0 else f"python -m qwen_experiment {size} {mode} {n} {config}"
                print(f"[Group {idx+1}, Segment {seg}] Run '{task_type}' via command: {cmd}")
                func(*args)

if __name__ == "__main__":
    main()
