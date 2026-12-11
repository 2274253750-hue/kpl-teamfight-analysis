from frames import *
import json
for n in range(7,14):
 c=json.loads(pathlib.Path(f'_work/cases/{n:02}.json').read_text(encoding='utf-8'));k='g6' if n<10 else 'g7';ts=list(range(c['start'],c['end']+1));out=Image.new('RGB',(len(ts)*72,207));d=ImageDraw.Draw(out)
 for j,t in enumerate(ts):
  im=shot(k,t);x=j*72;d.text((x,0),str(t));out.paste(im.crop((332,131,402,365)).resize((65,176)),(x,25))
 out.save(base/f'fog{n}.jpg',quality=95)
