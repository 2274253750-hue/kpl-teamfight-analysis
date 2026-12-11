"""Frames actually decoded from final files, sampled at evidence reveal boundaries."""
import io
import json
import math
import re
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont

BASE=Path(__file__).resolve().parents[2]
WORK=BASE/'_work'
D=WORK/'grading'/'r1v_frames'
FF=str(next((WORK/'btools').rglob('ffmpeg*.exe')))
font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',16)

def read(p):
    return json.loads(p.read_text(encoding='utf-8-sig'))

def extract(arg):
    n,version=arg
    k=f'{n:02}'; out=D/k/version
    out.mkdir(parents=True,exist_ok=True)
    movie=next((BASE/'可视化分析结果'/version).glob(f'{k}_*.mp4'))
    a=read(WORK/f'astra/analysis/{k}.json')
    c=read(WORK/f'cases/{k}.json')
    events=read(WORK/f'astra/layers/{k}/manifest.json')
    end=events[-1]['frame']
    card=read(WORK/'grading/cards.json')[k]
    obs={int(round(o['sec']*25)):o for o in card['snapshots']}
    slots={e['frame'] for e in events}|set(obs)
    slots.update(int(round(25*2*(r['t']-c['start']))) for r in c.get('rosters',[]))
    slots.add(end+100)
    expanded=set()
    for slot in slots:
        expanded.update(max(0,slot+i) for i in (-2,-1,0,1,2))
    slots=sorted(expanded)
    missing=[s for s in slots if not (out/f'{s:04}.jpg').exists()]
    ranges=[]
    for value in missing:
        if ranges and value==ranges[-1][-1]+1: ranges[-1].append(value)
        else: ranges.append([value])
    filt='select='+'+'.join(f'between(n\\,{g[0]}\\,{g[-1]})' for g in ranges)
    cmd=[FF,'-v','error','-threads','2','-i',str(movie),'-map','0:v','-an','-vf',filt,'-fps_mode','vfr','-threads','1','-c:v','mjpeg','-q:v','3','-f','image2pipe','-']
    buf=subprocess.check_output(cmd) if missing else b''
    imgs=re.findall(b'\xff\xd8.*?\xff\xd9',buf,re.S)
    assert len(imgs)==len(missing),(k,len(imgs),len(missing))
    for slot,data in zip(missing,imgs):
        (out/f'{slot:04}.jpg').write_bytes(data)
    cols=2; rows=(len(obs)+1)//2
    montage=Image.new('RGB',(1240,rows*183),'#141821')
    md=ImageDraw.Draw(montage)
    for j,(slot,o) in enumerate(obs.items()):
        im=Image.open(out/f'{slot+2:04}.jpg').convert('RGB')
        x=j%cols*620; y=j//cols*183
        md.text((x+2,y+2),f"{k} | {o['clock']} | {slot/25:.2f}s",font=font,fill='white')
        montage.paste(im.crop((1400,125,1892,201)).resize((370,57)),(x,y+25))
        montage.paste(im.crop((1668,470,1892,709)).resize((160,171)),(x+450,y+8))
        montage.paste(im.crop((42,937,789,988)).resize((440,30)),(x,y+87))
        montage.paste(im.crop((827,931,1346,1030)).resize((350,66)),(x,y+117))
    montage.save(out/'observations.jpg',quality=94)
    report={'observations':{slot:o['clock'] for slot,o in obs.items()},'samples':slots,'as_is_method_column':'bottom left'}
    (out/'samples.json').write_text(json.dumps(report,ensure_ascii=False),encoding='utf-8')
    return f'{k} {version} {len(slots)} frames'

if __name__=='__main__':
    with ThreadPoolExecutor(3) as pool:
        for status in pool.map(extract,[(n,v) for n in range(1,14) for v in (('4B','8B') if n%2 else ('8B','4B'))]):
            print(status,flush=True)
