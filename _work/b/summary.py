from frames import *
sets={7:('g6',[310,313,316,319,322]),8:('g6',[349,352,355,358,361]),9:('g6',[495,498,501,504]),10:('g7',[164,167,170,173,176,179]),11:('g7',[219,222,225,228,231,234]),12:('g7',[352,355,358,361,364,367,373]),13:('g7',[398,401,404,407,410])}
for num,(k,ts) in sets.items():
 out=Image.new('RGB',(1440,210*len(ts)));d=ImageDraw.Draw(out)
 for j,t in enumerate(ts):
  im=shot(k,t); y=j*210;d.text((0,y),str(t));out.paste(im.crop((0,0,346,346)).resize((189,189)),(28,y+5));out.paste(im.crop((340,0,1580,93)).resize((1000,75)),(224,y+1));out.paste(im.resize((343,192)),(1095,y+11));out.paste(im.crop((0,342,182,1060)).resize((70,210)),(1025,y));out.paste(im.crop((1760,342,1920,1060)).resize((48,210)),(1392,y));out.paste(im.crop((468,851,1463,1080)).resize((560,129)),(224,y+78))
 out.save(base/f'case{num}.jpg',quality=95)
