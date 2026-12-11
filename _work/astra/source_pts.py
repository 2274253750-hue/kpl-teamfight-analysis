"""Resolve seek targets to the source presentation timestamps of their evidence frames."""
import bisect
import json
import re
import subprocess
import sys
from pathlib import Path

RUN=Path(__file__).resolve().parent
WORK=RUN.parent
ROOT=WORK.parent
FF=str(next((WORK/"btools").rglob("ffmpeg*.exe")))

def source_times(n):
    path=RUN/"pts"/f"{n:02d}.json"
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    c=json.loads((WORK/f"cases/{n:02d}.json").read_text(encoding="utf-8-sig"))
    begin=max(0,c["start"]-.5)
    duration=c["end"]+.5-begin
    run=subprocess.run([FF,"-v","info","-ss",str(begin),"-t",str(duration),"-copyts","-threads","2","-i",
        str(ROOT/"比赛回放选材"/c["source"]),"-vf","showinfo","-an","-f","null","-"],capture_output=True,check=True)
    pts=[float(s) for s in re.findall(rb"\bn:\s*\d+ pts:\s*\d+ pts_time:([\d.]+)",run.stderr)]
    assert pts and pts==sorted(pts)
    path.parent.mkdir(exist_ok=True)
    temp=path.with_suffix(".partial")
    temp.write_text(json.dumps(pts),encoding="utf-8");temp.replace(path)
    return pts

def at_or_after(pts,t):
    return pts[bisect.bisect_left(pts,t-0.000001)]

def seek_displayed_frame(pts,source_time):
    # FFmpeg input seeking returns the first frame at or after the seek target.
    # Seek between the predecessor and the desired frame to avoid decimal roundoff.
    ix=max(0,bisect.bisect_right(pts,source_time+0.000001)-1)
    seek=(pts[ix-1]+pts[ix])/2 if ix else max(0,pts[ix]-.001)
    return seek,pts[ix]

if __name__=="__main__":
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(3) as executor:
        for n,p in zip(range(1,14),executor.map(source_times,range(1,14))):
            print(n,len(p),flush=True)
