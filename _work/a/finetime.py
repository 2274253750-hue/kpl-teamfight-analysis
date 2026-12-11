from timing import *
def find(name,interval,ref,x1,x2):
 dat=np.load(out/f'{name}.npz');ts=dat['pts'];fr=dat['frames'][:,:,x1:x2].astype(float)
 prev,new=[fr[np.abs(ts-q).argmin()] for q in ref]
 rows=[]
 for j,t in enumerate(ts):
  if interval[0]<=t<=interval[1]:
   a=np.abs(fr[j]-prev).mean();b=np.abs(fr[j]-new).mean()
   if b<a:
    print(name,ts[j-1],round(float(t),6),[round(v,3) for v in [a,b]])
    return ts[j-1],float(t)
 return 0,0
one=find('onepts',(7,7.5),(6.9,7.6),65,84)
two=find('twopts',(21.7,22.36),(21.75,22.4),178,224)
tie=find('twopts',(21,21.7),(21,21.8),178,224)
four=[find('fourpts',(a,b),(a,b),x,y) for a,b,x,y in [(151.4,151.9,125,167),(152.4,153,20,61),(153,153.7,125,167),(156.6,157.4,20,61),(166.5,167.1,20,61)]]
for i,tts in [(1,[*one]),(2,[*tie,*two]),(4,[t for pair in four for t in pair])]:
 ts=[round(float(t)-.00015,6) for t in tts]
 fs=list(C.ThreadPoolExecutor(4).map(grab,[(i,t) for t in ts]))
 im=Image.new('RGB',(1150,len(ts)*78));d=ImageDraw.Draw(im)
 for j,(fr,t) in enumerate(zip(fs,ts)):
  im.paste(fr.crop((225,0,1220,68)),(130,j*78));d.text((0,j*78+20),f'{tts[j]:.6f}',fill='white')
 im.save(out/f'fine{i}.png')
