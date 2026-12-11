from frames import *
import json
for n in range(7,14):
 c=json.loads(pathlib.Path(f'_work/cases/{n:02}.json').read_text(encoding='utf-8'));k='g6' if n<10 else 'g7';ts=[t for t in range(c['start'],c['end']+1) if t not in [ob['t'] for ob in c['observations']]]
 rows=len(ts);out=Image.new('RGB',(990,rows*64));d=ImageDraw.Draw(out)
 for j,t in enumerate(ts):
  im=shot(k,t);y=j*64;d.text((0,y),str(t));out.paste(im.crop((560,0,1395,92)).resize((750,64)),(60,y))
 out.save(base/f'data{n}.jpg',quality=96)
out=Image.new('RGB',(750,600)); d=ImageDraw.Draw(out)
for j,t in enumerate([504,504.1,504.2,504.3,504.4,504.5,504.6,504.7,504.8,504.9,505,505.1]):
 im=shot('g6',t);x=(j%3)*250;y=j//3*150;d.text((x,y),str(t));out.paste(im.resize((225,127)),(x,y+20))
out.save(base/'end9.jpg',quality=95)
