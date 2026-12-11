from frames import *
out=Image.new('RGB',(1380,700))
for i,t in enumerate([352,361,364,367,373]):
 im=shot('g7',t); part=Image.new('RGB',(280,700))
 part.paste(im.crop((0,365,150,1015)),(0,30));part.paste(im.crop((1780,365,1920,1015)),(140,30));ImageDraw.Draw(part).text((0,0),str(t));out.paste(part,(i*275,0))
out.save(base/'alive.jpg',quality=95)
