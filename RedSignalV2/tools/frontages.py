"""Final street-side inspection repairs. No new materials or collision shapes."""
from geometry import Model
from studio_v2 import read,write
def build(m):
 B=m.box;T=m.tube
 def face(x,z,yaw,length,height,n,deck,color,service=False):
  # Local right along wall, depth measured outward. Keep clear of footways.
  ux,uz={0:(1,0),90:(0,-1),180:(-1,0),270:(0,1)}[yaw]
  def pos(u,y,r):return (x+u*ux-uz*r,y,z+u*uz+ux*r)
  def slab(u,y,r,w,h,d,key):
   if d<.068:
    m.quad([pos(u+du*w/2,y+dy*h/2,r+d/2) for du,dy in [(-1,-1),(1,-1),(1,1),(-1,1)]],key,(-uz,0,ux))
   else:B(pos(u,y,r),(w,h,d),key,yaw)
  slab(0,.42,.029,length,.47,.064,'stone')
  slab(0,.712,.041,length,.111,.09,'trim')
  slab(0,height-.23,.057,length+.06,.22,.123,'metal')
  slab(0,height-.46,.046,length,.163,.096,color)
  gap=(length-.8)/n
  for i in range(n+1):
   u=(i-n*.5)*gap
   slab(u,height*.5,.032,.145,height-.26,.089,'stone')
   slab(u,.64,.063,.249,.894,.095,'metal')
  for y in deck:
   for i in range(n):
    u=(i-(n-1)*.5)*gap
    width=gap-.54
    air=service and i in (0,n-1)
    slab(u,y,.037,width,1.69,.082,'dark')
    slab(u,y,.088,width-.173,1.49,.036,'vents' if air else 'glass')
    if not air:
     for t in (-.166,.166):slab(u+t*width,y,.113,.049,1.56,.037,'metal')
     slab(u,y+.417,.114,width-.09,.052,.045,'chrome')
    slab(u,y-.873,.073,width+.154,.124,.173,'stone')
    slab(u,y+.892,.048,width+.05,.138,.097,'metal')
  for s in (-1,1):
   a=(length*.5-.29)*s
   T(pos(a,.255,.103),pos(a,height-.13,.103),.052,'chrome',8)
   for y in (.54,height*.5,height-.28):slab(a,y,.098,.178,.065,.159,'dark')
   T(pos(a,.255,.103),pos(a,.165,.167),.053,'metal',8)
   slab(a,.093,.126,.275,.06,.213,'grid')
  if len(deck)>1:slab(0,4.099,.05,length,.23,.114,'trim')
 # A has high clerestories so the workshop remains private.
 m.group('BayReturns',(-43,2.6,-151))
 for x,angle in [(-51.675,270),(-34.325,90)]:face(x,-151,angle,13.95,5.27,4,[2.52],'red',True)
 face(-43,-158.18,180,16.95,5.32,5,[3.529],'red',True)
 # Market glazing is primarily above eye level and cooler height.
 m.group('RetailReturns',(-21,2.24,-94.48))
 for x,angle in [(-26.16,270),(-16.02,90)]:face(x,-94.48,angle,14.51,4.24,4,[2.573],'green',True)
 # Leave the north stair window and service exit open.
 m.group('ArchiveReturns',(-4,4,32))
 face(-22.19,32.394,270,16.74,7.99,5,[2.49,6.14],'blue',True)
 face(-11,40.963,0,21.91,7.98,6,[2.49,6.14],'blue',True)
 face(16.965,30.5,90,13.36,8.22,4,[2.49,6.14],'blue',True)
 # A short lintel over the B entrance frames the illuminated sign.
 for x in (-4.94,4.94):
  B((x,5.92,23.75),(.056,3.94,.196),'chrome')
 for dx in (-3.65,-1.22,1.22,3.65):
  B((dx,6.863,23.798),(2.32,1.28,.155),'dark')
  B((dx,6.862,23.705),(2.21,1.172,.053),'glass')
  B((dx,6.86,23.66),(.061,1.172,.048),'metal')
 B((0,6.17,23.685),(9.93,.118,.214),'stone')
 B((0,7.59,23.77),(9.93,.11,.154),'chrome')
if __name__=='__main__':
 m=Model();build(m);m.save('RS37Returns',reuse=True)
 write('RS37Returns_edits',{})
