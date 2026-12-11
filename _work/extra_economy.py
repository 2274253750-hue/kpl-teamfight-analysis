from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from PIL import Image, ImageDraw
import io,json,sys,subprocess
from render_cases import WORK,ROOT,FF,game_crop

def sheet(ids):
    jobs=[]
    for n in ids:
        c=json.loads((WORK/f"cases/{n:02d}.json").read_text(encoding="utf-8-sig"))
        obs=c["observations"]
        for a,b in zip(obs,obs[1:]):
            gap=b["t"]-a["t"]
            if gap<2:continue
            count=max(2,round(gap/2))
            for i in range(1,count):
                jobs.append((c,round(a["t"]+gap*i/count,2)))
    def get(it):
        c,t=it
        b=subprocess.check_output([FF,"-loglevel","error","-ss",str(t),"-i",str(ROOT/"比赛回放选材"/c["source"]),"-frames:v","1","-vf",game_crop(c)+"scale=1280:720,crop=415:61:434:0","-f","image2pipe","-c:v","png","-"])
        return Image.open(io.BytesIO(b))
    with ThreadPoolExecutor(4) as ex: parts=list(ex.map(get,jobs))
    dx,dy,rows=490,64,(len(jobs)+1)//2
    out=Image.new("RGB",(2*dx,rows*dy))
    d=ImageDraw.Draw(out)
    for j,((c,t),im) in enumerate(zip(jobs,parts)):
        x,y=(j//rows)*dx,(j%rows)*dy
        d.text((x+2,y+10),f"{c['id']:02d} / {t:g}",fill="white")
        out.paste(im,(x+73,y))
    out.save(WORK/f"qa/econ{ids[0]}.png")

if __name__=="__main__":sheet(list(map(int,sys.argv[1:])))
