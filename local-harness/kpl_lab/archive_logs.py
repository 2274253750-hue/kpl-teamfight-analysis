import shutil
from pathlib import Path
from typing import Any

def archive(r: Any) -> str:
    lab = Path(__file__).resolve().parent
    work = lab.parents[1]
    out = work / '进化agent构建成绩' / '运行日志'
    out.mkdir(parents=True, exist_ok=True)
    src = lab.parent / 'experiment_bootstrap'
    dst = out / '引导与队列'
    dst.mkdir(parents=True, exist_ok=True)
    for f in src.glob('*.prompt.txt'):
        shutil.copy2(f, dst)
    for f in src.glob('*.response.txt'):
        shutil.copy2(f, dst)
    for f in src.glob('*.stderr.txt'):
        shutil.copy2(f, dst)
    for f in src.glob('*.test.txt'):
        shutil.copy2(f, dst)
    for f in src.glob('*.transcript.txt'):
        shutil.copy2(f, dst)
    for f in src.glob('*.commands.ps1.txt'):
        shutil.copy2(f, dst)
    return str(out)
