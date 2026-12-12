"""Rescue 07. One T junction with two 3 m lanes per arm. World coordinates in metres."""
import math
from math import sin,cos,pi
import numpy as np
from studio_v2 import read,write,vec
import ultra_lines as ul

WEST,EAST=-48.,-42.
CROSS=-40.53
CROSS_Z=(-118.45,-104.50)
def floors(m,solid,flat,line):
 # Rc7Zcdfg is one uninterrupted 6 m surface from the field gate to M09.
 # Keep its shoulder clear of the ambulance doors, even on the west return.
 solid(-52,-48,-119.6,-106.9,.034,'asphalt')
 solid(-42,-32.4,-128.75,-106.9,.182,'concrete')
 solid(-32.4,-15.6,-131.94,-124.1,.145,'concrete')
 solid(-38.5,-32.4,-131.94,-128.75,.145,'concrete')
 solid(-39,-28.6,-106.9,-95,.182,'concrete')
 solid(-52,-51,-106.9,-83,.182,'concrete')
 # Reclaim the northern part of the obsolete service street. Let the parking
 # apron meet the road at grade, with a footway returning around both corners.
 solid(-74,-72.1,-133,-128.75,.157,'concrete')
 solid(-72.1,-58.8,-133,-128.75,.119,'asphalt')
 # Dropped parking entrance. Open to the four 3.19 m bays and visibly
 # separated from the through lanes by a dashed white edge.
 for x in (-71.81,-68.62,-65.43,-62.24,-59.05):
  line(x,-129.17,x,-128.752,.126,.101,'ivory')
  line(x,-128.748,x,-128.22,.12,.101,'ivory')
 for x in (-71.94,-58.96):line(x,-132.96,x,-129.35,.13,.10,'stone')
 for i in range(8):
  x=-72.1+(i+.5)*13.3/8
  flat(x-.39,x+.39,-133.355,-133.245,.124,'white')
 solid(-58.8,-49,-133,-128.75,.157,'concrete')
 solid(-49,-48,-132,-128.75,.157,'concrete')
 solid(-42,-41,-132,-128.75,.157,'concrete')
 solid(-41,-38.5,-133,-128.75,.157,'concrete')
 for side,hx in [(-1,-49),(1,-41)]:
  a=(hx,.157,-132)
  for n in range(6):
   def corner(i,y,r):
    return (hx-side*r*cos(i*pi/12),y,-132-r*sin(i*pi/12))
   m.quad([a,corner(n,.157,1.),corner(n+1,.157,1.)],'concrete',(0,1,0))
   m.quad([corner(n,.157,1),corner(n,.112,1),corner(n+1,.112,1),corner(n+1,.157,1)],'stone',(-side,0,-1))
   m.quad([corner(n,.165,.86),corner(n,.165,.997),corner(n+1,.165,.997),corner(n+1,.165,.86)],'stone',(0,1,0))
 # Expansion joints stay within each panel, off the tactile strips.
 for x0,x1,z0,z1,h in [(-41.995,-32.401,-128.749,-106.904,.182),(-38.996,-28.605,-106.896,-95.012,.182),
                       (-38.49,-15.65,-131.93,-128.76,.145),(-32.39,-15.65,-128.75,-124.13,.145),
                       (-58.79,-49.01,-132.81,-128.755,.157),
                       (-40.99,-38.51,-132.81,-128.76,.157)]:
  nx,nz=round((x1-x0)/1.7),round((z1-z0)/1.7)
  for i in range(1,nx):
   x=x0+(x1-x0)*i/nx
   line(x,z0,x,z1,h+.004,.022,'trim')
  for i in range(1,nz):
   z=z0+(z1-z0)*i/nz
   line(x0,z,x1,z,h+.004,.022,'trim')
 for a,b in [(-74,-72.1),(-58.8,-49),(-41,-38.5)]:
  for lo,hi in zip(np.linspace(a,b,max(2,1+round(b-a)))[:-1],np.linspace(a,b,max(2,1+round(b-a)))[1:]):
   flat(lo+.012,hi-.012,-133,-132.85,.165,'stone')
 for x,z0,z1,h in [(-48.08,-132,-128.76,.157),(-41.92,-132,-128.76,.157),
                    (-41.92,-128.75,-106.90,.182),(-41.92,-106.90,-81.08,.182),(-48.08,-106.90,-81.08,.182)]:
  n=round((z1-z0)/1.25)
  for i in range(n):
   a=z0+i*(z1-z0)/n;b=z0+(i+1)*(z1-z0)/n
   flat(x-.078,x+.078,a+.014,b-.014,h+.008,'stone')

def details(m,B,flat,line,arrow,drain,post):
 # Keep the field ambulance and access to its rear doors.
 for x in (-51.70,-48.20):
  line(x,-115.52,x,-107.84,.047,.11,'ivory')
 line(-51.70,-107.84,-48.20,-107.84,.047,.11,'ivory')
 for j in range(7):line(-51.78+j*.495,-117.14,-51.36+j*.495,-115.84,.046,.09,'yellow')
 for x in (-50.77,-48.75):
  B((x,.118,-108.196),(.83,.169,.19),'trim')
  B((x,.21,-108.196),(.55,.023,.15),'yellow')
 flat(-52,-48.07,-107.43,-106.91,.044,'warning')
 # Tactile warning panels on both approaches. No stripe under the curb.
 for t in CROSS_Z:
  for x,h in [(-41.66,.182),(-48.34,.034 if t<-110 else .182)]:
   flat(x-.153,x+.153,t-1.17,t+1.17,h+.012,'warning')
   for dz in np.linspace(-1.04,1.04,12):
    for dx in [-.075,.075]:
     flat(x+dx-.029,x+dx+.029,t+dz-.031,t+dz+.031,h+.015,'amber')
 for z,h in [(-139.37,.143),(-132.66,.157)]:
  flat(CROSS-1.18,CROSS+1.18,z-.136,z+.136,h+.012,'warning')
  for i in range(12):
   x=CROSS-1.08+i*.196
   for dz in [-.066,.066]:flat(x-.03,x+.03,z+dz-.026,z+dz+.026,h+.015,'amber')
 # East footway guide leads from the north landing to the existing branch.
 for z in [-131.94,-128.75,-125.56,-122.37,-119.18,-115.99]:
  line(CROSS,z,CROSS,z+1.85,.17 if z<-129 else .195,.104,'amber')
 line(CROSS,-114.14,-39.7,-112.75,.195,.104,'amber')
 line(-39.7,-112.75,-35,-109.16,.195,.104,'amber')
 line(-35,-109.16,-35,-104.5,.195,.104,'amber')
 for x in (-37.35,-32.72):line(x-.79,-104.5,x+.79,-104.5,.195,.107,'amber')
 arrow(-38.827,-104.5,.197,-90,1.332,'amber');arrow(-30.45,-104.5,.197,90,1.332,'amber')
 for x,z in [(-39.3,-128.32),(-39.3,-116.82),(-41.74,-107.34)]:
  post(x,z,.182)
 for z in (-128.32,-121.20):post(-48.32,z,.110)
 # Three crossings use the same 2.40 m band and the same stripe spacing.
 for z in CROSS_Z:
  for i in range(8):
   x=-45+(i-3.5)*.70
   flat(x-.19,x+.19,z-1.2,z+1.2,.119,'white')
  for x0,x1,stop in [(-44.84,-42.31,z-2.46),(-47.69,-45.16,z+2.46)]:
   flat(x0,x1,stop-.15,stop+.15,.119,'white')
 flat(-47.69,-45.16,-131.27,-130.97,.119,'white')
 for x in (-47.76,-42.24):
  for a,b in [(-128.75,-119.96),(-116.94,-106.01),(-102.99,-81.22)]:
   flat(x-.055,x+.055,a,b,.119,'white')
 # Two-way flow. Paint first dashes on the same datum as the street beyond M09.
 for z in (-128.42,-123.72,-113.95,-109.01,-100.22,-94.5,-88.78,-83.56):
  flat(-45.07,-44.93,z-1.12,z+1.12,.119,'yellow')
 for x,z,angle in [(-43.5,-125.42,0),(-46.5,-125.42,180),(-43.5,-111.42,0),(-46.5,-111.42,180)]:
  arrow(x,z,.12,angle,2.28,'white')
 for z in (-126.86,-121.26,-115.44,-108.26,-101.07,-93.56,-86.19):
  drain(-42.58,z,.12,.317,.788)
 for z in (-129.36,-115.10,-100.89,-88.97):
  drain(-47.42,z,.12,.317,.788)

def junction_paint(m,scene):
 rt,parts=ul._load(scene)
 p=ul.Painter(m,parts)
 # Surface ownership changes across the old seam. Intersect each intended stripe
 # with all supporting triangles, at exactly the same height above the deck.
 def mark(x0,x1,z0,z1,material,label):
  area=0
  for k in ('V17','M35'):
   r=rt[k];area+=p.stripe(r,x0,x1,z0-r.center,z1-r.center,material,label)
  assert abs(area-(x1-x0)*(z1-z0))<.00005,(label,x0,x1,z0,z1,area)
 for j in range(8):
  z=-136+(j-3.5)*.7
  mark(CROSS-1.2,CROSS+1.2,z-.19,z+.19,'white','stripe')
 for x,a,b in [(-49.35,-138.69,-136.16),(-38.05,-135.84,-133.31)]:mark(x-.15,x+.15,a,b,'white','stop')
 # Respect both the main T and the junction at M34. South edge is unbroken up to the crossing.
 for a,b in [(-73.76,CROSS-1.48),(CROSS+1.48,-6.24)]:
  mark(a,b,-138.755,-138.645,'white','south')
 for a,b in [(-73.76,-72.12),(-58.78,-49),(CROSS+1.48,-6.24)]:
  mark(a,b,-133.355,-133.245,'white','north')
 for a,b in [(-73.76,-49.56),(-37.84,-6.24)]:
  n=round((b-a)/5.9)
  for j in range(n):
   x=a+(j+.5)*(b-a)/n
   mark(x-1.28,x+1.28,-136.07,-135.93,'yellow','axis')
 for x in (-47.76,-42.24):mark(x-.055,x+.055,-132,-128.75,'white','entry')
 # Return curves are tangent to both straight edge stripes. Do not draw through the zebra.
 m.group('Paint10',(2,0,-126))
 for side,x in [(-1,-49),(1,-41)]:
  def point(j,r):return (x-side*r*cos(j*pi/16),.124,-132-(r+.06)*sin(j*pi/16))
  for j in range(8 if side==-1 else 4):
   m.quad([point(j,1.185),point(j,1.295),point(j+1,1.295),point(j+1,1.185)],'white',(0,1,0))
 write('junction_paint',dict(p.count))
