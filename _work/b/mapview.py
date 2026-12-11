from frames import *
import json
for n in range(7,14):
 c=json.loads(pathlib.Path(f'_work/cases/{n:02}.json').read_text(encoding='utf-8')); k='g6' if n<10 else 'g7';ts=[ob['t'] for ob in c['observations']]
 out=Image.new('RGB',(len(ts)*260,285));d=ImageDraw.Draw(out)
 for j,t in enumerate(ts):
  out.paste(shot(k,t).crop((0,0,360,365)).resize((250,251)),(j*260,25));d.text((j*260,0),str(t))
 out.save(base/f'mapview{n}.jpg',quality=96)
