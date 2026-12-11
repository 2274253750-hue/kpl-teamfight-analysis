"""Compare each exported freeze with the source PTS and inspect its reviewed caption."""
import io
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

RUN = Path(__file__).resolve().parent
WORK = RUN.parent
ROOT = WORK.parent
DEST = ROOT / "可视化分析结果"
QA = RUN / "qa"
QA.mkdir(exist_ok=True)
FF = str(next((WORK / "btools/imageio_ffmpeg/binaries").glob("ffmpeg*.exe")))

def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))

def frame(path, when, vf="scale=1440:810"):
    data = subprocess.check_output([FF, "-hide_banner", "-loglevel", "error",
        "-ss", str(when), "-i", str(path), "-an", "-vf", vf,
        "-frames:v", "1", "-f", "image2pipe", "-c:v", "png", "-"])
    return Image.open(io.BytesIO(data)).convert("RGB")

def check(i):
    tag=f"{i:02d}"
    new=next((DEST/"8B").glob(f"{tag}*.mp4"))
    c=read(WORK/f"cases/{tag}.json")
    end=(c["end"]-c["start"])*c["speed"]+2
    last=frame(new,end)
    last.save(QA/f"{tag}.end.jpg",quality=94)
    source=ROOT/"比赛回放选材"/c["source"]
    original=frame(source,c["end"],"scale=1344:756,scale=448:252")
    shown=frame(new,end,"crop=1344:756:25:105:exact=1,scale=448:252")
    diff=float(np.abs(np.asarray(original,dtype=np.int16)-np.asarray(shown,dtype=np.int16)).mean())
    assert diff<8,(tag,diff)
    receipt={"source":source.name,"source_seconds":c["end"],"file":new.name,
             "film_seconds":end,"mean_abs_rgb_error_end_frame":round(diff,4)}
    (QA/f"{tag}.source-frame.json").write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding="utf-8")
    print(tag,round(diff,3),flush=True)

def contact(start,stop):
    font=ImageFont.truetype("C:/Windows/Fonts/msyh.ttc",18)
    ids=list(range(start,stop+1))
    sheet=Image.new("RGB",(1100,195*len(ids)),(16,25,33))
    for j,i in enumerate(ids):
        im=Image.open(QA/f"{i:02d}.end.jpg")
        y=j*195
        d=ImageDraw.Draw(sheet)
        d.text((4,y+8),f"{i:02d}",font=font,fill="white")
        sheet.paste(im.crop((32,7,470,68)),(60,y))
        sheet.paste(im.crop((22,665,1024,787)),(60,y+65))
    sheet.save(QA/f"review_{start:02d}-{stop:02d}.jpg",quality=95)

if __name__=="__main__":
    if sys.argv[1]=="sheet": contact(int(sys.argv[2]),int(sys.argv[3]))
    else:
        for arg in sys.argv[1:]:check(int(arg))
