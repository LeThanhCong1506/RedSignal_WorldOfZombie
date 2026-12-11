"""Packed procedural surface & typography atlas with edge padding for mipmaps."""
from PIL import Image,ImageFont,ImageDraw
import numpy as np
import math
from pathlib import Path
PALETTE=dict(concrete='a9aa9f',stone='c9c3b5',metal='738388',chrome='b2babe',dark='384853',trim='4c6669',black='20272a',glass='485f6a',glasslit='a0afa9',red='b34232',amber='d08b45',green='326e63',white='e7e5db',ivory='dcd5bd',blue='416985',wood='966942',vents='536166',grid='41575c',warning='e4a942',asphalt='4b5051',floor='aaa9a1',tile='dad8c9',ceiling='d2d2c7',panels='acb1ad',windows='4f656d',brick='947166',lamp='fff5d2',paint='aabaaf',stripe='ede7d6',rubber='252a29',yellow='edbc4d')
def rgb(h):return tuple(bytes.fromhex(h))
def atlas(signs,path):
 rng=np.random.default_rng(3507)
 result=Image.new('RGB',(2048,2048))
 uv={}
 def paste(k,i,tile,w,h,y0):
  nx=2048//w;x=i%nx*w;y=i//nx*h+y0
  assert y+h<=2048,k
  result.paste(tile,(x,y))
  uv[k]=((x+5)/2048,1-(y+h-5)/2048,(x+w-5)/2048,1-(y+5)/2048)
 y,x=np.indices((256,256))
 for i,(k,col) in enumerate(PALETTE.items()):
  b=np.array(rgb(col),float)
  low=np.asarray(Image.fromarray(np.uint8(rng.random((17,17))*255)).resize((256,256),Image.Resampling.BICUBIC),float)/128-1
  strength=6.0 if k in ('floor','brick','stone','wood','tile','asphalt','concrete') else 2.4
  f=rng.normal(0,strength,x.shape)+low*strength*1.5
  f-=np.maximum(0,y-207)*.20+np.maximum(0,27-y)*.23
  if k in ('glass','glasslit','windows'):
   f+=np.where(y>132+low*6,-14,9)+np.clip(31-abs(x*.67+y-159),0,26)*.72
   if k=='windows':f-=np.where((x%64<4)|(y%116<8),31,0)
  if k in ('chrome','metal','wood','panels'):
   f+=np.sin(y*.51+low*(4 if k=='wood' else .5))*strength*.6+np.cos(y/29)*8
  if k in ('ceiling','tile','floor','panels','concrete'):
   f-=np.where((x%64<2)|(y%64<2),25,0);f+=np.where((x%64==2)|(y%64==2),10,0)
   if k=='ceiling':f-=np.where((x%5==1)&(y%5==1),18,0)
  if k=='brick':f+=np.where(((x+(y//32%2)*31)%64<3)|(y%32<3),41,0)
  if k=='vents':f+=np.where(y%16<7,-43,20)+np.where(y%16==8,37,0)
  if k=='grid':f+=np.where((y%18<2)|(x%18<2),45,-22)
  if k=='warning':f-=np.where((x+y)%82<42,149,0)
  if k=='stripe':f-=np.where((y%66)<8,52,0)
  arr=np.uint8(np.clip(b+(f[:,:,None]),0,255))
  paste(k,i,Image.fromarray(arr),256,256,0)
 styles={'navy':('193140','e4ebdf','e2a947'),'black':('1b272c','f5e6bd','c88b41'),'green':('1c524f','fffbe9','b8d6c1'),'red':('9a3026','fff8de','ffb449'),'gold':('e6aa43','1a282c','543b23')}
 for i,(t,ratio,sty) in enumerate(signs):
  if t.startswith('@'):
   from inside_plates import display
   paste('sign'+str(i),i,display(t,ratio),512,64,1024)
   continue
  bg,fg,bar=map(rgb,styles[sty]);tile=Image.new('RGB',(512,128),bg);g=ImageDraw.Draw(tile)
  g.rounded_rectangle((9,7,502,120),radius=4,width=2,outline=bar)
  lines=t.split('|')
  for j,line in enumerate(lines):
   font=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',90)
   x0,y0,x1,y1=g.textbbox((0,0),line,font=font)
   tmp=Image.new('RGB',(max(x1-x0,1),y1-y0),bg)
   ImageDraw.Draw(tmp).text((-x0,-y0),line,font=font,fill=fg if j==0 or sty=='green' else bar)
   h=int(min((77 if len(lines)==1 else 34),ratio*115*tmp.height/tmp.width))
   h=max(15,h)
   w=min(int(tmp.width/tmp.height*h*4/ratio),459)
   ly=64 if len(lines)==1 else (38+52*j)
   tile.paste(tmp.resize((max(w,1),h),Image.Resampling.LANCZOS),((512-w)//2,ly-h//2))
  paste('sign'+str(i),i,tile.resize((512,64),Image.Resampling.LANCZOS),512,64,1024)
 result.save(path)
 return uv
