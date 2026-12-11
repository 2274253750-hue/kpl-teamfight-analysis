from look import *
def strip(i,ts,crop,path,cols=4):
 fs=list(C.ThreadPoolExecutor(5).map(grab,[(i,t) for t in ts]));w=crop[2]-crop[0];h=crop[3]-crop[1]
 im=Image.new('RGB',(w*cols,(h+18)*((len(ts)+cols-1)//cols)));d=ImageDraw.Draw(im)
 for j,(fr,t) in enumerate(zip(fs,ts)):
  x=(j%cols)*w;y=(j//cols)*(h+18)
  im.paste(fr.crop(crop),(x,y));d.text((x+5,y+h),str(t),fill='white')
 im.save(out/path,quality=96)
if __name__=='__main__':
 for i,ts in [(1,[0,3,6,9,13.7,14.04]),(2,[0,4,9,15,21,28,33,37]),(3,[0,4,8,12,17.7])]:
  strip(i,ts,(0,0,225,225),f'map{i}.jpg')
 strip(2,[0,0.4,0.8,1.2,1.6,2,2.4,2.8,3.2],(0,225,230,720),'ranks.jpg',5)
