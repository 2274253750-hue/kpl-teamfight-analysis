from strip import *
import math
ranges=[(1,0,13.7,1),(2,0,37,1),(3,0,17.7,1),(4,150,167,1),(4,411.5,430,1),(5,247,262,1)]
for idx,(i,a,b,st) in enumerate(ranges,1):
 ts=[a+x*st for x in range(int((b-a)/st)+1)]
 fs=list(C.ThreadPoolExecutor(5).map(grab,[(i,t) for t in ts]))
 w,h=320,180;cols=5
 im=Image.new('RGB',(w*cols,(h+16)*math.ceil(len(ts)/cols)));d=ImageDraw.Draw(im)
 for n,(fr,t) in enumerate(zip(fs,ts)):
  x=n%cols*w;y=n//cols*(h+16);im.paste(fr.resize((w,h)),(x,y));d.text((x+3,y+h),str(t),fill='white')
 im.save(out/f'audit{idx}.jpg',quality=89)
strip(1,[12.7,13,13.3,13.7,13.95,14.04],(350,0,940,245),'end1.jpg',2)
strip(2,[0,1.5,1.6,1.65,1.7,1.75,1.8,1.85,1.9,1.95,2,2.1,2.2,2.3,2.5,2.7],(75,225,220,720),'updates.png',8)
