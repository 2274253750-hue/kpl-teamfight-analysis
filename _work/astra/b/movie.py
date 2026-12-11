from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from PIL import Image,ImageDraw
import hashlib,json,subprocess,sys
from frames import ff

ROOT=Path.cwd()
DIR=Path("_work/astra/b/film")
MOV=Path("可视化分析结果/Astra-6.2-Ultra")
TS={
7:[.12,2.12,4.12,6.12,8.12,16.12,18.24,20.12,22.12,25.0],
8:[.12,2.12,4.12,6.12,8.12,10.12,21.0],
9:[.12,10.12,14.4,14.60,14.64,14.68,14.76,14.80,15.08,17.0],
10:[.12,14.12,18.12,20.12,24.12,31.0],
11:[.12,4.12,6.12,10.12,14.12,17.0],
12:[.12,18.12,20.12,22.12,24.12,26.12,30.12,36.12,43.0],
13:[.12,6.12,10.12,13.0]}
def movie(n):
    source=next(MOV.glob(f"{n:02}_*.mp4"))
    times=TS[n]; indexes=[round(t*25) for t in times]
    filtered="+".join(f"eq(n\\,{k})" for k in indexes)
    out=DIR/f"{n:02}"
    out.mkdir(parents=True,exist_ok=True)
    meta=out/"meta.json"
    stat=source.stat()
    info=json.loads(meta.read_text(encoding="utf-8")) if meta.exists() else {}
    if info.get("mtime")!=stat.st_mtime_ns or info.get("frames")!=indexes:
        cmd=[str(ff),"-v","error","-nostdin","-threads","2","-i",str(source),"-an","-vf",
             f"select={filtered}","-fps_mode","passthrough","-frames:v",str(len(times)),"-threads","1","-q:v","2","-y",str(out/"film-%02d.jpg")]
        subprocess.run(cmd,check=True)
        with source.open("rb") as fh: sha=hashlib.file_digest(fh,"sha256").hexdigest()
        meta.write_text(json.dumps(dict(mtime=stat.st_mtime_ns,filename=source.name,sha256=sha,frames=indexes),ensure_ascii=False),encoding="utf-8")
    for first in range(0,len(times),3):
        ts=times[first:first+3]
        sheet=Image.new("RGB",(1380,258*len(ts)),"#191920")
        d=ImageDraw.Draw(sheet)
        for j,t in enumerate(ts):
            y=j*258; i=first+j
            im=Image.open(out/f"film-{i+1:02}.jpg")
            def paste(box,x,dy,width,height):
                sheet.paste(im.crop(box).resize((width,height),Image.Resampling.LANCZOS),(x,y+dy))
            d.text((4,y+1),f"{n:02} MP4 {t:.2f}s frame {indexes[i]}",fill="white")
            paste((320,95,1140,178),207,0,585,60)
            paste((1377,99,1902,223),800,0,425,100)
            paste((23,863,1364,1034),0,126,1030,131)
            paste((1643,457,1900,736),1030,96,145,157)
            paste((1390,458,1635,704),1172,96,154,155)
            paste((374,171,964,300),0,31,357,78)
            if n==9:
                paste((630,151,917,546),372,57,83,115)
                paste((1380,95,1900,753),1158,0,202,255)
        sheet.save(out/f"sheet-{first}.jpg",quality=95)
    print(n,len(times),flush=True)

if __name__=="__main__":
    with ThreadPoolExecutor(2) as ex:
        list(ex.map(movie,map(int,sys.argv[1:])))
