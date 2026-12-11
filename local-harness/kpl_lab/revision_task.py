import sys
from pathlib import Path
import json
from typing import Tuple, List
from local_harness import Registry, load_plugin
import sys

def run(size: str, mode: str, n: int, config: str, parentconfig: str, images: List[str], skills: Tuple = ()) -> None:
    base = Path(__file__).parent / 'runs' / config / size / mode / n
    old = Path(__file__).parent / 'runs' / parentconfig / size / mode / n

    base.mkdir(parents=True, exist_ok=True)

    with open(old / 'analysis.json', 'r', encoding='utf-8') as f:
        original_draft = json.load(f)

    revision_instruction = "复核原稿，根据已收到的画面和时码修正字幕、方法、区域和经济，仍输出同一格式"
    revision_payload = {
        "n": n,
        "mode": mode,
        "model": f'qwen3-vl:{size}b-instruct-q4_K_M',
        "skills": list(skills),
        "images": list(images),
        "log_dir": str(base),
        "revision": revision_instruction + " " + json.dumps(original_draft, ensure_ascii=False, separators=(',', ':'))
    }

    r = Registry()
    load_plugin(Path(__file__).with_name('plugins.py'), r)
    r.invoke('draft', revision_payload)

if __name__ == "__main__":
    size = sys.argv[1]
    mode = sys.argv[2]
    n = sys.argv[3]
    config = sys.argv[4]
    parentconfig = sys.argv[5]
    images = sys.argv[6:]
    run(size, mode, n, config, parentconfig, images)
