from frames import *
from pathlib import Path
import json
for n in range(7,14):
 c=json.loads(Path(f'_work/cases/{n:02}.json').read_text(encoding='utf-8'));k='g6' if n<10 else 'g7'
 st,en=int(c['start']),int(c['end']);ts=list(range(st,en+1));out=Image.new('RGB',(900,((len(ts)+3)//4)*105));d=ImageDraw.Draw(out)
 for j,t in enumerate(ts):
  im=shot(k,t); x=j%4*225;y=j//4*105;d.text((x,y),str(t));out.paste(im.crop((0,780,1920,1080)).resize((224,55)),(x,y+16));out.paste(im.crop((340,0,1620,110)).resize((224,31)),(x,y+72))
 out.save(base/f'audit{n}.jpg',quality=90)
