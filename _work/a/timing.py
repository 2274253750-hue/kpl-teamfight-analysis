from look import *
import re,numpy as np,subprocess as sp
def series(i,a,b,cr):
 x,y,w,h=cr
 cmd=[str(f),'-hide_banner','-loglevel','info','-copyts','-ss',str(a),'-i',str(src[i-1]),'-vf',f'scale=1280:720,crop={w}:{h}:{x}:{y},format=gray,showinfo','-fps_mode','passthrough','-t',str(b),'-an','-c:v','rawvideo','-f','rawvideo','-pix_fmt','gray','pipe:1']
 p=sp.run(cmd,capture_output=True);raw=p.stdout
 n=len(raw)//(w*h);frames=np.frombuffer(raw[:w*h*n],dtype=np.uint8).reshape(n,h,w)
 pts=[float(t) for t in re.findall(r'\bpts_time:([\d.]+)',p.stderr.decode(errors='replace'))][:n]
 if len(pts)!=n:print(n,len(pts))
 return frames,pts
def detect(i,a,b,cols,roi,name,sens,md=0.23):
 x,y,w,h=roi
 fr,ts=series(i,a,b,roi)
 assert len(fr)
 prev=None;last=-100
 cuts=[]
 for n,(cur,t) in enumerate(zip(fr,ts)):
  if t>b:break
  if prev is None or (t-last>=md and np.mean(np.abs(cur.astype(float)-prev.astype(float)))>sens):
   cuts.append(n);prev=cur;last=t
 print(name,[(round(ts[n],4)) for n in cuts])
 im=Image.new('RGB',(w*cols,(h+19)*((len(cuts)+cols-1)//cols)));d=ImageDraw.Draw(im)
 for j,n in enumerate(cuts):
  xx=j%cols*w;yy=j//cols*(h+19);im.paste(Image.fromarray(fr[n]),(xx,yy));d.text((xx,yy+h),f'{ts[n]:.4f}',fill='white')
 im.save(out/f'{name}.png')
 # nearest frame temporal fine tuning done after intermediate shot
 np.savez_compressed(out/f'{name}.npz',frames=fr,pts=ts)
if __name__=='__main__':
 detect(1,5,8,4,(595,4,91,26),'onepts',2)
 detect(2,18,24,3,(530,31,226,23),'twopts',2)
 detect(4,150,167.3,4,(546,2,182,42),'fourpts',2)
