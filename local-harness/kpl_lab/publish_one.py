import shutil
from pathlib import Path

def publish(src, dest_name):
    lab = Path(__file__).resolve().parent
    work = lab.parents[1]
    a = (lab.parent / src).resolve()
    if not a.exists() or not a.is_file() or not a.is_relative_to(lab.parent):
        raise FileNotFoundError(f"Source {src} not found or outside lab.parent")
    dest = (work / '进化agent构建成绩' / dest_name).resolve()
    if not dest.parent.exists():
        dest.parent.mkdir(parents=True)
    shutil.copy2(a, dest)
    return str(dest)
