from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json
import subprocess
from PIL import Image, ImageDraw

work = Path("_work/astra/b")
ff = next(Path("_work/btools").rglob("*.exe"))
sources = Path("比赛回放选材")

def read_case(case_id):
    return json.loads(Path(f"_work/cases/{case_id:02}.json").read_text(encoding="utf-8"))

def frame(case_id, case, t):
    path = work / f"{case_id:02}-{t}.jpg"
    if not path.exists():
        subprocess.run([str(ff), "-loglevel", "error", "-ss", str(t), "-threads","2","-i",
                        str(sources/case["source"]), "-frames:v","1","-q:v","2",
                        "-threads","1",str(path)], check=True)
    return path

def sheets(case_id):
    c = read_case(case_id)
    times = list(range(c["start"], c["end"]+1))
    paths = [frame(case_id,c,t) for t in times]
    for first in range(0,len(times),8):
        sub = times[first:first+8]
        d = Image.new("RGB",(640*2,240*((len(sub)+1)//2)), "black")
        bar = Image.new("RGB",(1080,70*len(sub)), "black")
        bd = ImageDraw.Draw(bar)
        for i,t in enumerate(sub):
            im = Image.open(paths[first+i]); x = i%2*640; y = i//2*240
            ImageDraw.Draw(d).text((x,y),f"{case_id:02} - {t}",fill="white")
            d.paste(im.resize((398,224)),(x,y+15))
            d.paste(im.crop((0,0,360,365)).resize((222,224)),(x+399,y+15))
            bar.paste(im.crop((323,0,1590,103)).resize((1014,70)),(66,i*70))
            bd.text((2,i*70+21),str(t))
        d.save(work/f"{case_id:02}-field-{first}.jpg",quality=92)
        bar.save(work/f"{case_id:02}-bar-{first}.jpg",quality=94)

if __name__ == "__main__":
    with ThreadPoolExecutor(max_workers=3) as executor:
        list(executor.map(sheets,range(7,14)))
