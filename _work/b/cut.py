from frames import *
from PIL import ImageStat
import re
cmd=[str(ff),'-hide_banner','-loglevel','info','-copyts','-ss','503.8','-i',str(sources['g6']),'-an','-vf',r"select=between(t\,504.15\,504.40),crop=340:340:0:0,scale=90:90,showinfo",'-frames:v','10','-fps_mode','passthrough','-threads','1','-y',str(base/'cut_%02d.png')]
p=sp.run(cmd,stdout=sp.PIPE,stderr=sp.PIPE,timeout=35)
pts=[(int(i),v) for i,v in re.findall(r'n:\s*(\d+) pts:\s*\d+ pts_time:([\d.]+)',p.stderr.decode(errors='replace'))]
out=Image.new('RGB',(110*len(pts),116));d=ImageDraw.Draw(out)
for j,v in pts:
 f=base/f'cut_{j+1:02d}.png'
 if f.exists():out.paste(Image.open(f),(j*110,20));d.text((j*110,0),v)
print(pts);out.save(base/'cut9.png')
