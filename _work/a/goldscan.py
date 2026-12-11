from timing import *
fr,ts=series(2,0,22.4,(525,30,235,26))
last=None;frames=[]
for j,(a,t) in enumerate(zip(fr,ts)):
 b=np.concatenate([a[:,:52],a[:,180:]],axis=1).astype(float)
 if t>22.35:break
 if last is None or np.abs(last-b).mean()>3.5:
  last=b;frames.append((j,t))
w,h=245,47
im=Image.new('RGB',(w*4,h*((len(frames)+3)//4)));d=ImageDraw.Draw(im)
for idx,(j,t) in enumerate(frames):
 x=idx%4*w;y=idx//4*h;im.paste(Image.fromarray(fr[j]),(x,y));d.text((x,y+27),f'{t:.3f}',fill='white')
im.save(out/'gold_complete.png')
