import pathlib as P,sys,subprocess as S,io,concurrent.futures as C
from PIL import Image,ImageDraw
f=next(P.Path(r"C:\Users\22742\.codex\visualizations").rglob("ffmpeg*.exe"))
src=sorted(P.Path('比赛回放选材').glob('*.mp4'))
out=P.Path('_work/a')
def grab(arg):
 i,t=arg
 name=out/f"{i}-{t:g}.jpg"
 if not name.exists():
  data=S.check_output([str(f),'-loglevel','error','-threads','2','-ss',str(t),'-i',str(src[i-1]),'-frames:v','1','-vf','scale=1280:720','-c:v','mjpeg','-q:v','2','-f','image2pipe','pipe:1'])
  name.write_bytes(data)
 return Image.open(name)
def sheet(i,ts,cols=2):
 frames=list(C.ThreadPoolExecutor(5).map(grab,[(i,t) for t in ts]))
 w=640
 h=360
 im=Image.new('RGB',(w*cols,(h+24)*((len(ts)+cols-1)//cols)))
 d=ImageDraw.Draw(im)
 for n,(fr,t) in enumerate(zip(frames,ts)):
  x=(n%cols)*w;y=(n//cols)*(h+24)
  im.paste(fr.resize((w,h)),(x,y))
  d.text((x+3,y+h),str(t),fill='white')
 im.save(out/f'sheet{i}.jpg',quality=89)
def hud(i,ts):
 fs=list(C.ThreadPoolExecutor(4).map(grab,[(i,t) for t in ts]))
 im=Image.new('RGB',(1050,90*len(ts)));d=ImageDraw.Draw(im)
 for n,(fr,t) in enumerate(zip(fs,ts)):
  im.paste(fr.crop((190,0,1210,88)),(30,n*90));d.text((0,n*90),str(t),fill='white')
 im.save(out/f'hud{i}.jpg',quality=96)
if __name__=='__main__':
 i=int(sys.argv[1]);ts=[float(t) for t in sys.argv[2].split(',')]
 sheet(i,ts);hud(i,ts)
