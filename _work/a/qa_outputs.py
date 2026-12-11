from look import *
import json
from PIL import ImageStat
qa=P.Path('_work/qa')
exports=P.Path('可视化分析结果')
def readframe(path,t,sc=''):
 args=[str(f),'-loglevel','error','-ss',str(t),'-i',str(path),'-an','-frames:v','1']
 if sc:args+=['-vf',sc]
 args+=['-c:v','mjpeg','-q:v','2','-f','image2pipe','pipe:1']
 return Image.open(io.BytesIO(S.check_output(args))).convert('RGB')
when={1:[12.14,14.76,28.0],2:[.6,4.06,42.54,44.68,75],3:[16.18,24.2,36.3],4:[6.68,14.12,34.3],5:[17.2,27.2,38.0],6:[16.2,24.2,31]}
def make(i):
 p=next(exports.glob(f'{i:02d}_*.mp4'));c=json.loads(P.Path(f'_work/cases/{i:02d}.json').read_text('utf8'))
 vals=when[i];img=Image.new('RGB',(1500,len(vals)*475));draw=ImageDraw.Draw(img)
 for k,t in enumerate(vals):
  fr=readframe(p,t); st=min(c['end'],c['start']+t/c['speed']);sf=readframe(P.Path('比赛回放选材')/c['source'],st,'scale=1280:720')
  # Three readings with the corresponding raw observer frame.
  ix=0;iy=k*475
  img.paste(fr.crop((1393,111,1892,380)).resize((400,215)),(0,iy))
  img.paste(fr.crop((1393,402,1892,748)).resize((360,250)),(0,iy+215))
  img.paste(fr.crop((25,880,1370,1047)).resize((1090,136)),(400,iy))
  img.paste(sf.resize((530,298)),(400,iy+155))
  img.paste(fr.crop((25,105,1369,861)).resize((530,298)),(950,iy+155))
  draw.text((405,iy+138),f'Source {st:.3f} s',fill='white');draw.text((955,iy+138),f'Export {t:.3f} s',fill='white')
  if i==2 and k in (0,1): fr.crop((1392,763,1895,1057)).save(qa/f'02.roster{k}.png')
 img.save(qa/f'{i:02}.comparison.jpg',quality=88)
if __name__=='__main__':
 for k in sys.argv[1:]: make(int(k))
