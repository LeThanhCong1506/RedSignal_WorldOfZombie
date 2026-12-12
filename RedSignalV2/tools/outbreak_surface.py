"""RS54. Worn paint, laminated glass, road film and original evacuation paper."""
from PIL import Image, ImageDraw, ImageFont
from finishes import atlas as base, rgb
import numpy as np
import math, random

SWATCHES=dict(rust='965031',char='282524',dust='9d907b',cracks='415963',
 broken='31414b',scorched='464042',dirtyRed='ac4634',dirtyBlue='456886',
 dirtyWhite='c3c4bb',dirtyGreen='46766a',dirtyGold='d09a37',dirtyMetal='78868c',
 slick='303437',cinder='3e3d3c',slip='535960',rub='323333',news='c9c7b7',
 notice='efdfba',ticket='8ca6a2',board='946f48',shard='93a7a7',chip='807d75',
 bleed='6c3629',letter='ddd1bc')

def fracture(tile,r,open_window):
 d=ImageDraw.Draw(tile,'RGBA')
 x,y=(142,119) if open_window else (89,152)
 spokes=[(i+r.uniform(-.23,.23))*math.tau/15 for i in range(15)]
 last=[(x,y)]*15
 for rad in (11,22,34,57,94,151,297):
  new=[]
  for ang in spokes:
   t=ang+r.uniform(-.095,.095)
   a=rad*r.uniform(.79,1.16)
   new.append((x+a*math.cos(t),y+a*math.sin(t)))
  for i,q in enumerate(new):
   d.line([last[i],q],(212,224,220,r.randint(92,191)),1 if rad>34 else 2)
   if r.random()<max(.18,1-rad/150):
    d.line([new[i-1],q],(178,200,199,r.randint(40,151)))
    if r.random()<.31:
     d.polygon([last[i],q,new[i-1]],(156,192,191,r.randint(24,97)))
  last=new
  if rad==(57 if open_window else 11):
   d.polygon(new,(21,28,31,255),(185,213,214,255),2)
   if open_window:
    for i in (1,4,7,8,12):
     a,b=new[i-1],new[i]
     d.polygon([a,b,(.59*a[0]+.41*x,.59*a[1]+.41*y)],(69,89,94,255))
 return tile

def paper(tile,r,k):
 d=ImageDraw.Draw(tile,'RGBA')
 fg=(38,45,48,238);bar=(142,45,29,238) if k=='notice' else fg
 def title(y,s,h,color):
  d.text((15,y),s,font=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',h),fill=color)
 if k=='news':
  title(6,'MERIDIAN',41,fg);title(56,'LAST TRAIN OUT',26,fg)
  d.rectangle((17,93,122,154),(63,73,69,246))
  for i in range(7):
   x=18+14*i;d.rectangle((x,r.randint(101,138),x+12,154),(31,39,38,225))
  for x,y in [(16,161),(135,92)]:
   for z in range(y,239,7):d.rectangle((x,z,x+r.randint(62,104),z+2),fg)
 elif k=='notice':
  title(7,'EVACUATE',41,bar);title(60,'NORTH GATE',32,fg)
  d.polygon([(126,106),(205,158),(150,158),(150,201),(102,201),(102,158),(48,158)],bar)
  title(207,'SECTOR  07    /    B',24,fg)
 elif k=='ticket':
  title(10,'TRANSIT',46,fg);title(68,'R-071  /  22:30',29,fg)
  for x in range(16,235,4):d.line((x,137,x,188),fg,r.randint(1,4))
  title(200,'4125   6023  220',24,fg)
 else:
  title(14,'RELIEF   /   07',29,fg)
  for y in range(73,212,15):d.line((21,y,r.randint(115,238),y),fg,3)
 d.line((4,99,247,124),(49,45,42,82),3);d.line((13,103,247,128),(245,234,198,141),4)
 return tile

def atlas(signs,path):
 assert len(signs)<=16
 uv=base(signs,path)
 with Image.open(path) as source:im=source.copy()
 rng=np.random.default_rng(5426);r=random.Random(461)
 y,x=np.indices((256,256))
 def noise(w,h=None):
  return np.asarray(Image.fromarray(rng.normal(size=(h or w,w)).astype('f')).resize((256,256),Image.Resampling.BICUBIC))
 for i,(key,hue) in enumerate(SWATCHES.items()):
  mist=noise(8);grit=noise(256);fine=noise(58)
  soil=mist*.55+fine*.38+grit*.3+noise(22)*.32
  level=4*grit+8*soil+4*noise(136,5)
  if key.startswith('dirty') or key in ('char','rust','scorched','dust'):
   edge=(np.abs(x-128)/128)**6+(y/256)**3
   level+=noise(90,7)*6-np.maximum(0,edge-.4)*18+np.sin(y*.035)*7
   mask=np.clip((soil+edge*.66-(.4 if key in ('rust','scorched') else 1.27))*1.92,0,1)[:,:,None]
   patina=np.array(rgb('7c442d' if key not in ('char','scorched') else '282122'))+18*soil[:,:,None]
   a=(1-mask)*rgb(hue)+mask*patina
  elif key in ('cracks','broken'):
   level=2*grit+3*mist+np.where(y>118+7*mist,-14,7)+.6*np.clip(45-abs(x*.77+y-173),0,45)
   a=rgb(hue)
  else:
   a=rgb(hue)
   if key in ('slip','slick','rub'):level=3*grit+4*soil+noise(5,100)*2
   if key=='rub':level+=np.where((x%69<9)|((y+x//2)%52<7),14,0)
  tile=Image.fromarray(np.clip(a+level[:,:,None],0,255).astype('uint8'))
  if key in ('cracks','broken'):fracture(tile,r,key=='broken')
  if key in ('letter','ticket','news','notice'):
   tile=paper(tile,r,key).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
  if key.startswith('dirty'):
   d=ImageDraw.Draw(tile,'RGBA')
   for _ in range(23):
    t=r.randint(0,228);s=r.randint(15,250);u=t+r.randint(4,44);v=s+r.randint(-9,4)
    d.line((t,s,u,v),(42,37,35,116),2);d.line((t,s+2,u,v+2),(206,202,181,104))
  x0=i%8*256;y0=1280+i//8*256
  im.paste(tile,(x0,y0))
  uv[key]=((x0+5)/2048,1-(y0+251)/2048,(x0+251)/2048,1-(y0+5)/2048)
 im.save(path)
 return uv
