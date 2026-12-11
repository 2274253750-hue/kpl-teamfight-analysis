"""Inspect visible final captions in representative encoded MP4s against source end frames."""
import io
import json
import subprocess
import sys
from pathlib import Path
from PIL import Image, ImageDraw
from run_local_analysis import WORK, ROOT, FFMPEG


def extract(path, seconds):
    data=subprocess.check_output([str(FFMPEG),"-loglevel","error","-ss",str(seconds),
        "-i",str(path),"-frames:v","1","-vcodec","mjpeg","-f","image2pipe","-"])
    return Image.open(io.BytesIO(data)).convert("RGB")

for n in sys.argv[1:]:
    case=json.loads((WORK/"cases"/f"{int(n):02d}.json").read_text(encoding="utf-8-sig"))
    dest=next((ROOT/"可视化分析结果").glob(f"{int(n):02d}_*.mp4"))
    ts=(case["end"]-case["start"])*case["speed"]+2
    encoded=extract(dest,ts)
    original=extract(ROOT/"比赛回放选材"/case["source"],case["end"])
    sheet=Image.new("RGB",(1400,590),"#131d25")
    sheet.paste(original.resize((640,360)),(0,0))
    sheet.paste(encoded.resize((720,405)),(660,0))
    sheet.paste(encoded.crop((24,878,1370,1056)),(0,411))
    ImageDraw.Draw(sheet).text((6,373),f'case {case["id"]}: source {case["end"]:.2f}s / final MP4 {ts:.2f}s',fill="white")
    sheet.save(WORK/"qa"/f"{int(n):02d}.model-film.jpg",quality=95)
