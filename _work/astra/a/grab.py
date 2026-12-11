from pathlib import Path
import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

from PIL import Image, ImageDraw

ROOT = Path.cwd()
OUT = ROOT / '_work/astra/a'
FF = next((ROOT / '_work/btools/imageio_ffmpeg/binaries').glob('ffmpeg*.exe'))
EXTRA = {1:[4.5,5.2,7.3,11.35],2:[1.95,19,23.7,25.5,30],3:[9,9.5,10,10.5,11],4:[151.55,152.7,165.7,166.5],5:[417.5,421,422,423,424,426,427.5],6:[253.5,254,254.5,255.5,256,256.5,257.5,258,258.5]}

def case(i):
    return json.loads((ROOT/f'_work/cases/{i:02}.json').read_text(encoding='utf-8'))

def path(i,t):
    return OUT/f'{i:02}_{str(t).replace(".","p")}.jpg'

def grab(job):
    i, t, src = job
    dest=path(i,t)
    if not dest.exists():
        subprocess.run([str(FF),'-nostdin','-hide_banner','-loglevel','error','-ss',str(t),'-threads','1','-i',str(src),'-frames:v','1','-vf','scale=1280:720','-threads','1','-q:v','2',str(dest)],check=True)

def sheet(i,ts,suffix=''):
    jobs = [(i,t,ROOT/'比赛回放选材'/case(i)['source']) for t in ts]
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(grab,jobs))
    for k in range(0,len(ts),6):
        sel=ts[k:k+6];w,h=600,337
        im=Image.new('RGB',(2*w,((len(sel)+1)//2)*(h+19)))
        d=ImageDraw.Draw(im)
        for n,t in enumerate(sel):
            x=n%2*w;y=n//2*(h+19)
            with Image.open(path(i,t)) as fr:
                im.paste(fr.resize((w,h)),(x,y));d.text((x+3,y+h),f'{i:02}   source {t}s',fill='white')
        im.save(OUT/f'sheet{i}{suffix}_{k//6}.jpg',quality=91)

if __name__=='__main__':
    for i in range(1,7):
        sheet(i,[o['t'] for o in case(i)['observations']]);sheet(i,EXTRA[i],'plus')
