from frames import *
for k,ts in [('g6',[318,351,354,356,496,497,505]),('g7',[226,227,229,233,399,400,406])]:
 out=Image.new('RGB',(1250,260*len(ts)));d=ImageDraw.Draw(out)
 for j,t in enumerate(ts):
  im=shot(k,t);y=j*260;d.text((0,y),str(t));out.paste(im.crop((0,0,346,346)).resize((244,244)),(28,y));out.paste(im.resize((455,256)),(275,y));out.paste(im.crop((0,340,190,1040)).resize((68,250)),(740,y));out.paste(im.crop((1720,340,1920,1040)).resize((70,250)),(818,y));out.paste(im.crop((365,300,1250,850)).resize((340,225)),(900,y))
 out.save(base/f'{k}mapmore.jpg',quality=95)
