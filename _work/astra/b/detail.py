from pathlib import Path
from PIL import Image,ImageDraw
work=Path("_work/astra/b")
for n,times in [(10,[171,174,176]),(11,[228,233]),(12,[361,362,363,364,365,366,367,373]),(13,[403,404,405,406,407])]:
    for start in range(0,len(times),4):
        ts=times[start:start+4]; canvas=Image.new("RGB",(331*len(ts),708))
        for i,t in enumerate(ts):
            im=Image.open(work/f"{n:02}-{t}.jpg")
            x=i*331
            ImageDraw.Draw(canvas).text((x,0),str(t))
            canvas.paste(im.crop((0,365,158,908)).resize((130,446)),(x,24))
            canvas.paste(im.crop((1750,365,1920,908)).resize((140,446)),(x+132,24))
            canvas.paste(im.crop((680,115,1250,300)).resize((330,106)),(x,475))
            canvas.paste(im.crop((0,0,345,345)).resize((122,122)),(x,582))
        canvas.save(work/f"{n:02}-details-{start}.jpg",quality=96)
