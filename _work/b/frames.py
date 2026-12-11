import subprocess as sp, pathlib,sys,io,math,concurrent.futures
from PIL import Image,ImageDraw
base=pathlib.Path('_work/b')
ff=next(pathlib.Path('_work/btools').rglob('*.exe'))
sources={k:next(pathlib.Path('比赛回放选材').glob(p)) for k,p in [('g6','*G6*'),('g7','*G7*'),('rec','Record*')]}
def shot(k,t):
 f=base/f'{k}_{t}.jpg'
 if not f.exists():sp.run([str(ff),'-loglevel','error','-ss',str(t),'-i',str(sources[k]),'-frames:v','1','-q:v','2','-threads','1',str(f)],check=True)
 return Image.open(f)
def sheet(k,ts,mode='small'):
 imgs=[]
 for t in ts:
  im=shot(k,t)
  if mode=='bar': im=im.crop(((320,0,1590,125) if k!='rec' else (0,540,720,630)));im.thumbnail((920,85))
  elif mode=='map': im=im.crop((0,0,380,350));im.thumbnail((270,250))
  elif mode=='small':im.thumbnail((350,235))
  else:im.thumbnail((740,460))
  imgs.append((t,im))
 w=max(i.width for _,i in imgs);h=max(i.height for _,i in imgs)+22;cols={'bar':1,'map':4,'small':4}.get(mode,2)
 out=Image.new('RGB',(w*cols,h*math.ceil(len(imgs)/cols))); d=ImageDraw.Draw(out)
 for n,(t,i) in enumerate(imgs):x=n%cols*w;y=n//cols*h;out.paste(i,(x,y+19));d.text((x,y),str(t))
 out.save(base/f'{k}_{mode}_{ts[0]}.jpg',quality=92)
if __name__=='__main__':
 k=sys.argv[1];ts=[int(x) for x in sys.argv[2].split(',')]; mode=sys.argv[3] if len(sys.argv)>3 else 'small';sheet(k,ts,mode)
