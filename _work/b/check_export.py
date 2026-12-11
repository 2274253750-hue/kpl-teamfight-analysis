from frames import *
import json
checks={7:[313,314,318,319,322],8:[352,353,354,356,361],9:[497,502,504,505],10:[164,176,179],11:[226,229,234],12:[352,367,373],13:[401,406,407]}
qa=pathlib.Path('_work/qa')
def audit(n):
 c=json.loads(pathlib.Path(f'_work/cases/{n:02}.json').read_text(encoding='utf-8'))
 path=next(pathlib.Path('可视化分析结果').glob(f'{n:02}_*.mp4'),None)
 if not path:return
 for t in checks[n]:
  video_sec=(t-c['start'])*2+.12
  f=qa/f'b{n:02}_{t}.jpg'
  if not f.exists() or f.stat().st_mtime < path.stat().st_mtime:
   sp.run([str(ff),'-loglevel','error','-ss',str(video_sec),'-i',str(path),'-an','-frames:v','1','-vf','format=yuvj420p','-q:v','2','-y',str(f)],check=True)
  frame=Image.open(f); out=Image.new('RGB',(1350,500));out.paste(frame.crop((1392,104,1900,748)).resize((395,500)),(0,0));out.paste(frame.crop((24,875,1378,1058)).resize((940,130)),(400,0));out.paste(frame.crop((22,102,1372,865)).resize((540,305)),(400,135));out.paste(frame.crop((1393,763,1901,1058)).resize((372,216)),(950,145));out.paste(shot('g6' if n<10 else 'g7',t).crop((350,0,1570,110)).resize((790,65)),(415,432));out.save(base/f'aud{n}_{t}.jpg',quality=94)
if __name__=='__main__':
 for n in map(int,sys.argv[1:]):audit(n)

