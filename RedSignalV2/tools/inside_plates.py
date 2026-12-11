"""Small original graphic surfaces in the same atlas as all interior signs."""
from PIL import Image,ImageDraw,ImageFont
import random
def display(key,ratio):
 rng=random.Random(key)
 w=round(256*ratio);h=256
 sky='#91a7ad';wh='#f6f1de';amber='#ffbe5f';red='#d26146';teal='#66b6a9';navy='#142c3a';steel='#476372'
 dst=Image.new('RGB',(w,h),navy)
 d=ImageDraw.Draw(dst)
 def line(points,color,r=3):d.line(points,fill=color,width=r)
 def rect(x,y,u,v,c):d.rectangle((x,y,u,v),fill=c)
 def words(x,y,s,c=wh,size=21):
  f=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',size)
  d.text((x,y),s,font=f,fill=c,anchor='lt')
 if key.startswith('@ch'):
  n=int(key[3:])
  fog=['#616f72','#6e8283','#4f6169'][n-1]
  rect(0,0,w,256,fog)
  # Three different static camera views in the evacuation office.
  if n==1:
   rect(0,0,w,106,sky)
   for i in range(11):
    x=i*53-25;y=rng.randrange(15,95)
    rect(x,y,x+48,131,steel)
    for j in range(4,47,11):
     for z in range(y+6,125,13):rect(x+j,z,x+j+5,z+6,navy)
   d.polygon([(0,241),(168,110),(219,110),(w,239)],fill='#313f47')
   for yy in (124,150,189,226):
    line((191,yy,189,yy+16),wh,4)
   for a in range(6):line((80+42*a,166,66+44*a,184),sky,13)
  if n==2:
   for x in (0,135,270):
    rect(x,32,x+120,153,navy)
    for y in range(38,144,9):line((x,y,x+120,y),steel,4)
    rect(x+7,102,x+114,108,amber)
   for x in (130,268):
    line((x,150,x+(x-150),228),sky,4)
   for x in (71,275):
    rect(x,145,x+34,187,steel)
    d.polygon([(x,145),(x+28,132),(x+62,132),(x+34,145)],fill=sky)
    d.polygon([(x+34,145),(x+62,132),(x+62,171),(x+34,187)],fill=navy)
  if n==3:
   rect(0,0,w,118,sky)
   for x in range(0,w,66):rect(x,rng.randrange(44,93),x+52,126,steel)
   d.ellipse((25,87,w-30,225),fill=steel,outline=wh,width=5)
   for x in (174,241):line((x+18,128,x-7,187),wh,12)
   line((170,156,246,156),wh,11)
  for y in range(0,h,9):line((0,y,w,y),fog,1)
  rect(0,0,w,47,navy);rect(0,209,w,256,navy)
  words(16,24,'0%d    '%n+['AVENUE','BAY 02','ROOF'][n-1],wh,24)
  words(17,215,'23   38   0%d'%n,teal,22)
  d.ellipse((w-45,23,w-29,39),fill=red)
 elif key=='@register':
  rect(0,0,w,56,'#194c53')
  words(18,24,'TRANSFER    /    07',wh,26)
  for i,(s,st,col) in enumerate([('BAY   01','AWAY',amber),('BAY   02','HOLD',amber),('ROOF   B','CLEAR',teal),('EAST   RAIL','STOP',red)]):
   y=61+44*i
   line((0,y,w,y),steel,2);rect(20,y+10,28,y+32,col)
   words(42,y+10,s,wh,21);words(w-108,y+10,st,col,21)
 elif key=='@map':
  rect(0,0,w,256,'#d9d4bc');rect(0,0,w,55,navy)
  words(18,22,'MERIDIAN    /    EVACUATION',wh,26)
  for i in range(14):
   for j in range(4):
    x=i*48+14;y=61+j*46
    rect(x,y,x+38,y+38,'#94a5a0')
    rect(x+3,y+5,x+25,y+21,'#71868b')
  line((44,196,153,196,153,104,296,104,296,196,430,196,430,105,w-22,105),navy,14)
  line((44,196,153,196,153,104,296,104,296,196,430,196,430,105,w-22,105),amber,6)
  for x,y,label in [(44,196,'A'),(296,104,'M'),(430,196,'B')]:
   d.ellipse((x-20,y-20,x+20,y+20),fill=red)
   words(x-9,y-11,label,wh,26)
 elif key=='@paper':
  rect(0,0,w,h,'#ded7bb');rect(21,25,w-22,53,steel)
  for j in range(6):
   y=76+j*27
   rect(18,y,30,y+11,steel)
   rect(47,y+2,w-rng.randrange(15,60),y+8,'#788990')
  line((w-63,176,w-35,194,w-18,155),red,6)
 else:raise ValueError(key)
 return dst.resize((512,64),Image.Resampling.LANCZOS)
