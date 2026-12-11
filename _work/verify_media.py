"""Validate each MP4 and resolve each sampled source time to its frame PTS."""
import concurrent.futures
import hashlib
import json
import re
import subprocess
from pathlib import Path
from render_cases import ROOT,WORK,FF,DEST

def read(p):
    return json.loads(p.read_text(encoding="utf-8-sig"))

def resolve(item):
    src,t=item
    p=subprocess.run([FF,"-hide_banner","-loglevel","info","-ss",str(t),"-copyts","-threads","2","-i",str(src),"-vf","showinfo","-an","-frames:v","1","-f","null","-"],capture_output=True,check=True)
    m=re.search(rb"\bn:\s*0 pts:\s*(\d+) pts_time:\s*([\d.]+)",p.stderr)
    return dict(pts=int(m[1]),seconds=float(m[2]))

def verify(n):
    c=read(WORK/f"cases/{n:02}.json")
    ts=sorted(set([o["t"] for o in c["observations"]+c["rosters"]+read(WORK/f"econ/{n:02}.json")]))
    src=ROOT/"比赛回放选材"/c["source"]
    with concurrent.futures.ThreadPoolExecutor(3) as ex:
        pts=dict(zip(ts,ex.map(resolve,[(src,t) for t in ts])))
    mp4=next(DEST.glob(f"{n:02}_*.mp4"))
    info=subprocess.run([FF,"-hide_banner","-i",str(mp4)],capture_output=True).stderr.decode("utf-8","replace")
    dur=re.search(r"Duration: (\d+):(\d+):([\d.]+)",info)
    dur=float(dur[1])*3600+float(dur[2])*60+float(dur[3])
    expected=(c["end"]-c["start"])*c["speed"]+6
    assert abs(dur-expected)<.065,(mp4,dur,expected)
    assert re.search(r"Video: h264.*1920x1080.*25 fps", info) and "Audio: aac" in info,info
    progress=subprocess.run([FF,"-nostats","-progress","pipe:1","-loglevel","error","-xerror","-threads","4","-i",str(mp4),"-map","0:v:0","-map","0:a:0","-f","null","-"],capture_output=True,check=True)
    frames=int(re.findall(rb"frame=(\d+)",progress.stdout)[-1])
    assert abs(frames/25-dur)<.05,(mp4,frames,dur)
    with mp4.open("rb") as handle: digest=hashlib.file_digest(handle,"sha256").hexdigest()
    result=dict(id=n,file=mp4.name,bytes=mp4.stat().st_size,sha256=digest,duration=dur,frames=frames,video="H.264 / 1920×1080 / 25 fps",audio=next(l.strip().split("Audio: ")[-1] for l in info.splitlines() if "Audio: " in l),decoded=True,source_frames=pts)
    (WORK/f"qa/{n:02}.media.json").write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
    print(n,dur,frames,"ok",flush=True)

if __name__=="__main__":
    import sys
    for n in map(int,sys.argv[1:]):verify(n)
