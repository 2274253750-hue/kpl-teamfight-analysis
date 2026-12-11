from frames import ff, read_case, sources, work
from PIL import Image, ImageDraw
import re, subprocess
pattern = work/"cut9-%02d.jpg"
cmd=[str(ff),"-hide_banner","-loglevel","info","-copyts","-ss","503.9","-threads","2","-i",str(sources/read_case(9)["source"]),"-an","-vf",
     r"select=between(t\,504.15\,505.0),showinfo","-fps_mode","passthrough","-threads","1","-q:v","3","-y",str(pattern)]
r=subprocess.run(cmd,stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=True)
rows=[(int(i),float(t)) for i,t in re.findall(r"n:\s*(\d+) pts:\s*\d+ pts_time:([\d.]+)",r.stderr.decode(errors="replace"))]
canvas=Image.new("RGB",(1050,((len(rows)+3)//4)*163))
for i,t in rows:
    im=Image.open(work/f"cut9-{i+1:02}.jpg")
    x=i%4*262; y=i//4*163
    canvas.paste(im.resize((260,146)),(x,y+16))
    ImageDraw.Draw(canvas).text((x,y),str(t))
canvas.save(work/"cut9-sheet.jpg",quality=96)
print(rows)
