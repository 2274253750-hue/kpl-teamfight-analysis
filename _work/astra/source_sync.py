"""Match exported broadcast frames to the held original VFR source frame at close event boundaries."""
import subprocess
import re
import numpy as np

from render import FF, ROOT, RUN, DEST, load_data, write


def clip(path,start,count,game_crop=""):
    args=[FF,"-hide_banner","-copyts","-ss",f"{start:.8f}","-threads","2","-i",str(path),"-an",
          "-vf",game_crop+"scale=336:189:flags=lanczos,format=rgb24,showinfo","-frames:v",str(count),
          "-fps_mode","passthrough","-threads","1","-pix_fmt","rgb24","-f","rawvideo","-"]
    p=subprocess.run(args,check=True,capture_output=True)
    frames=np.frombuffer(p.stdout,dtype=np.uint8).reshape(-1,189,336,3).astype(np.int16)
    pts=[float(x) for x in re.findall(r" n:\s*\d+ pts:\s*\d+ pts_time:([\d.]+)",p.stderr.decode("utf-8","replace"))]
    return frames,pts[:len(frames)]


def check(n,check_points):
    c=load_data(n)
    movie=next(DEST.glob(f"{n:02d}_*.mp4"))
    source=ROOT/"比赛回放选材"/c["source"]
    rows=[]
    for start,count in check_points:
        ts=c["start"]+start/2
        src,sp=clip(source,ts-.18,32)
        out,op=clip(movie,start-.0001,count,"crop=1344:756:16:96,")
        for frame,t in zip(out,op):
            time=c["start"]+t/2
            ref=max(i for i,s in enumerate(sp) if s<=time+1e-7)
            mae=np.abs(src-frame).mean(axis=(1,2,3))
            best=int(mae.argmin())
            rows.append(dict(output_t=t,source_clock_s=round(time,6),expected_source_pts=sp[ref],best_pixel_match_pts=sp[best],
                             expected_mae=round(float(mae[ref]),3),best_mae=round(float(mae[best]),3)))
    return rows


if __name__=="__main__":
    result={}
    for n,spans in {1:[(14.64,5)],2:[(42.28,4),(44.52,4)],6:[(22.04,17)],9:[(14.52,11)]}.items():
        result[n]=check(n,spans)
        print(n,[(o['output_t'],o['expected_source_pts'],o['best_pixel_match_pts']) for o in result[n]],flush=True)
    write(RUN/"media"/"source_pts_check.json",result)
