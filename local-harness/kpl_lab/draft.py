import sys
from pathlib import Path
from typing import List

def main():
    import json
    from local_harness import Registry, load_plugin
    from pathlib import Path
    import os
    
    # 解析命令行参数
    args = sys.argv[1:]
    if len(args) < 4:
        print("Usage: python -m kpl_lab.draft <size> <mode> <n> <config> [skill paths ...]")
        sys.exit(1)
    
    size = args[0]
    mode = args[1]
    n = args[2]
    config = args[3]
    skills = args[4:]
    
    # 设置基础目录
    base = Path(__file__).parent / 'runs' / config / size / mode / n
    base.mkdir(parents=True, exist_ok=True)
    
    # 创建Registry并加载插件
    r = Registry()
    plugins_path = Path(__file__).with_name('plugins.py')
    if plugins_path.exists():
        load_plugin(plugins_path, r)
    
    # 调用draft接口
    model = f'qwen3-vl:{size}b-instruct-q4_K_M'
    result = r.invoke('draft', {
        'n': n,
        'mode': mode,
        'model': model,
        'skills': skills,
        'images': [],
        'log_dir': str(base),
        'revision': None
    })
    
    # 生成analysis.json
    analysis_path = base / 'analysis.json'
    with open(analysis_path, 'w', encoding='utf-8') as f:
        json.dump(json.loads(result), f, indent=2, ensure_ascii=False)
    
    print(f"Analysis saved to {analysis_path}")

if __name__ == "__main__":
    main()
