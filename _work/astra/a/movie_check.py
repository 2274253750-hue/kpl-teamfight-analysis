"""Decode checkpoint frames from the final MP4 and prepare contact sheets for review."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from PIL import Image, ImageDraw
import sys, json, subprocess
from grab import FF

ROOT=Path.cwd()
OUT=ROOT/'_work/astra/a/film'
MOV=ROOT/'可视化分析结果/Astra-6.2-Ultra'
CHECKS={1:[.12,10.48,14.60,14.68,18.12,28.6],2:[.12,4.0,42.24,42.40,44.52,44.64,66.00,74.8],3:[8.08,16.08,18.96,19.08,24.12,36.2],4:[3.40,5.52,6.56,14.04,33.12,34.40],5:[17.08,19.08,20.92,21.08,27.08,38],6:[15.04,18.08,20.04,22.04,22.12,22.16,30.4]}

def file(i,t):return OUT/f'{i:02}_{t:.2f}.jpg'

def run(i):
    OUT.mkdir(parents=True,exist_ok=True)
    movie=max(MOV.glob(f'{i:02}_*.mp4'),key=lambda f:f.stat().st_mtime_ns)
    times=CHECKS[i]
    def decode(t):
        fn=file(i,t)
        if fn.exists() and fn.stat().st_mtime_ns>=movie.stat().st_mtime_ns:return
        subprocess.run([str(FF),'-nostdin','-v','error','-y','-ss',str(t),'-threads','2','-i',str(movie),'-an','-frames:v','1','-threads','1','-q:v','2',str(fn)],check=True)
    with ThreadPoolExecutor(2) as pool:list(pool.map(decode,times))
    for start in range(0,len(times),4):
        selected=times[start:start+4]
        sheet=Image.new('RGB',(1400,244*len(selected)),'#222222'); d=ImageDraw.Draw(sheet)
        for idx,t in enumerate(selected):
            im=Image.open(file(i,t));y=idx*244
            def paste(b,x,dy,w,h): sheet.paste(im.crop(b).resize((w,h),Image.Resampling.LANCZOS),(x,y+dy))
            d.text((2,y),f'{i:02} film {t:.2f}s',fill='white')
            paste((440,96,990,157),140,0,450,50)
            paste((1378,106,1900,225),610,0,500,114)
            paste((16,864,1360,1031),0,91,1095,136)
            paste((1390,475,1631,716),1110,0,211,211)
            paste((1645,477,1902,715),0,18,130,120)
            if i==2 and t<=4:paste((1378,771,1901,1030),570,0,535,235)
        sheet.save(OUT/f'board_{i:02}_{start//4}.jpg',quality=94)
    print(i,movie.name,len(times),flush=True)

if __name__=='__main__':
    for arg in sys.argv[1:]:run(int(arg))
