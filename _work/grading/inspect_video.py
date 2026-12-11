"""Decode both frozen submissions and retrieve evidence from their rendered frames."""
import concurrent.futures,subprocess,re,json,math,io
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import numpy as np
from freeze import read,write,G,W,ROOT
FF=str(next((W/'btools').rglob('ffmpeg*.exe')))
cards=read(G/'cards.json');frozen=read(G/'freeze.json')['files']
font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',17)
out=G/'visual2';out.mkdir(exist_ok=True)
def analyse(k,code):
 c=cards[k];start=c['start'];dur=(c['end']-start)*2
 meta=frozen[k]['submissions'][code];movie=ROOT/meta['video_path'];label=movie.parent.name
 folder=(W/('render' if label=='4B' else '8b/render')/k)
 events=[0];ds=[float(x) for x in re.findall(r'^duration ([\d.]+)',(folder/'panels.ffconcat').read_text(),re.M)]
 for d in ds[:-1]:events.append(events[-1]+round(d*25))
 locs={max(0,round(s['sec']*25)+adj) for s in c['snapshots'] for adj in (-1,0,1)}
 locs.update(max(0,x+adj) for x in events for adj in (0,2))
 locs.add(round((dur+3)*25));locs=sorted(locs)
 def ff(path,fr,scale=None):
  filt="select="+"+".join(f"eq(n\\,{n})" for n in fr)
  return subprocess.check_output([FF,'-v','error','-threads','2','-i',str(path),'-vf',filt,'-fps_mode','vfr','-frames:v',str(len(fr)),'-an','-f','image2pipe','-threads','1','-c:v','mjpeg','-q:v','3','-'])
 buf=ff(movie,locs)
 spans=[(m.start(),m.end()) for m in re.finditer(b'\xff\xd8.*?\xff\xd9',buf,re.S)]
 assert len(spans)==len(locs),(k,code,len(spans),len(locs))
 imgs={f:buf[a:b] for f,(a,b) in zip(locs,spans)}
 rects={'economic':(1400,115,1890,382),'map':(1398,410,1886,745),'method':(40,890,801,1050),'judgment':(816,890,1361,1050),'list':(1398,771,1891,1050)}
 def sample(im,r):
  return np.array(im.crop(r).resize(((r[2]-r[0])//4,(r[3]-r[1])//4)),dtype=np.float32)
 panels=[]
 for path in sorted(folder.glob('panel*.png')):
  with Image.open(path) as im:panels.append({key:sample(im,r) for key,r in rects.items()})
 matched=[]
 for idx in locs:
  im=Image.open(io.BytesIO(imgs[idx])).convert('RGB');regions={}
  expected=max(i for i,e in enumerate(events) if e<=idx)
  for key,r in rects.items():
   arr=sample(im,r)
   errs=[float(abs(arr-z[key]).mean()) for z in panels]
   regions[key]=[expected,round(errs[expected],2),int(np.argmin(errs)),round(min(errs),2)]
  matched.append([idx,regions])
 casefile=out/f'{k}-{code}';casefile.mkdir(exist_ok=True)
 for fi in sorted({round(s['sec']*25) for s in c['snapshots']}|{locs[-1]}):
  (casefile/f'{fi:04d}.jpg').write_bytes(imgs[fi])
 # Two legible strips for each observation, keyed to the actual output frame.
 rows=[]
 for s in c['snapshots']+[dict(sec=(dur+3),clock='停留')]:
  fi=round(s['sec']*25);im=Image.open(io.BytesIO(imgs[fi])).convert('RGB')
  row=Image.new('RGB',(1350,123),'#10161d');d=ImageDraw.Draw(row)
  d.text((4,3),f"{k} {code} {fi/25:.2f}s {s['clock']}",font=font,fill='white')
  for r,pos,size in [((1408,160,1880,212),(230,0),(330,36)),((38,930,802,986),(562,0),(535,39)),((820,892,1364,1040),(0,38),(385,85)),((1668,474,1890,685),(394,36),(159,86)),((1408,708,1888,746),(559,43),(418,33)),((416,105,1090,166),(558,80),(475,43))]:
   row.paste(im.crop(r).resize(size),pos)
  row.paste(im.crop((1420,474,1656,712)).resize((120,120)),(1107,0))
  row.paste(im.crop((25,105,1369,861)).resize((114,74)),(1231,29))
  rows.append(row)
 sheet=Image.new('RGB',(1350,len(rows)*124),'#d4d4d4')
 for i,row in enumerate(rows):sheet.paste(row,(0,i*124))
 sheet.save(out/f'{k}-{code}.jpg',quality=92)
 return (k,code,dict(events=events,checks=matched,selected=len(locs),film=meta['video_sha']))
if __name__=='__main__':
 tasks=[(k,code) for k,c in cards.items() for code in c['order']]
 with concurrent.futures.ThreadPoolExecutor(3) as ex:
  for k,code,d in ex.map(lambda pair:analyse(*pair),tasks):
   write(out/f'{k}-{code}.json',d)
