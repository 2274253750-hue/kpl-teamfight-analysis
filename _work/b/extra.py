from frames import *
for k,ts in [('g6',[310,313,316,318,319,320,321,322,351,352,354,355,356,358,361,496,497,498,501,504,505]),('g7',[227,228,229,230,231,233,234,399,400,401,404,406,407,409,410])]:
 out=Image.new('RGB',(1620,76*len(ts)));d=ImageDraw.Draw(out)
 for j,t in enumerate(ts):
  im=shot(k,t); y=j*76;d.text((0,y),str(t));out.paste(im.crop((343,0,1840,74)),(40,y))
 out.save(base/f'{k}extra.jpg',quality=95)
