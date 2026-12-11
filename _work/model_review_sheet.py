import sys, subprocess, io, json
from pathlib import Path
from PIL import Image, ImageDraw
from run_local_analysis import WORK, ROOT, FFMPEG

for arg in sys.argv[1:]:
    case = json.loads((WORK/"cases"/f"{int(arg):02d}.json").read_text(encoding="utf-8-sig"))
    obs = case["observations"]
    chosen = sorted({0, len(obs)//2, len(obs)-2, len(obs)-1})
    sheet = Image.new("RGB", (1320,400*((len(chosen)+1)//2)))
    draw = ImageDraw.Draw(sheet)
    for j,i in enumerate(chosen):
        t=obs[i]["t"]
        data=subprocess.check_output([str(FFMPEG),"-loglevel","error","-ss",str(t),"-i",
            str(ROOT/"比赛回放选材"/case["source"]),"-frames:v","1","-q:v","3","-vcodec","mjpeg","-f","image2pipe","-"])
        im=Image.open(io.BytesIO(data)).convert("RGB")
        x,y=(j%2)*660,(j//2)*400
        sheet.paste(im.resize((660,371)), (x,y))
        draw.text((x+3,y+375),f'{case["id"]:02d}   SOURCE {t:.2f}   GAME {obs[i]["clock"]}',fill="white")
    sheet.save(WORK/"model"/f"{int(arg):02d}.frames.jpg", quality=92)
