"""Wrap the east corner of the same block, including the west landing at V15."""
from geometry import Model
from studio_v2 import read,write,D
import numpy as np
KEY='RS51Return'
def geometry(m):
 m.group('Return51',(-12,0,-115))
 def strip(x0,x1,z0,z1,h,mat,rise=0):
  m.quad([(x,h(x,z)+rise,z) for x,z in [(x0,z0),(x0,z1),(x1,z1),(x1,z0)]],mat,[0,1,0])
 def box(a,b,c,d,h):
  m.collision(((a+b)/2,(h-.026)/2,(c+d)/2),(b-a,h+.026,d-c))
 def grade(x,z):
  slope=min(1,max(0,(z+113.7)/5.1))
  return .145+.037*slope-min(1,max(0,(x+9.06)/1.67))*(.0025+.037*slope)
 # Match the old forecourt edge and the new pavement at the two ends.
 for a,b in [(-17.6,-15.6),(-15.6,-9.06),(-9.06,-7.39),(-7.39,-7.06)]:
  for lo,hi in [(-131.94,-124.1),(-124.1,-113.7),(-113.7,-108.6)]:
   if a< -15.61 and lo< -124.11:continue
   strip(a,b,lo,hi,grade,'concrete')
 for a,b in [(-17.6,-9.06),(-9.06,-7.39),(-7.39,-7.06)]:
  for i in range(4):
   lo=-113.7+i*1.275
   box(a,b,lo,lo+1.275,grade((a+b)/2,lo+.6375))
 box(-17.6,-7.06,-124.1,-113.7,.145)
 box(-15.6,-7.06,-131.94,-124.1,.145)
 for j in range(1,6):
  x=-9.06-1.628333333*j
  for lo,hi in [(-131.94 if x> -15.6 else -124.1,-113.70),(-113.70,-108.6)]:
   strip(x-.011,x+.011,lo,hi,grade,'trim',.005)
 for z in np.linspace(-131.94,-108.60,15)[:-1]:
  for a,b in [(-15.6 if z< -124.1 else -17.6,-9.06),(-9.06,-7.39)]:
   strip(a,b,z+.003,z+.024,grade,'trim',.005)
 for z in (-111.6,-117.1,-122.6,-128.1):
  strip(-9.57,-9.265,z-.524,z+.524,grade,'metal',.007)
  strip(-9.53,-9.305,z-.475,z+.475,grade,'dark',.010)
  for n in range(11):
   zz=z+(n-5)*.087
   strip(-9.54,-9.295,zz-.013,zz+.013,grade,'chrome',.013)
 # Lower to the 0.049 m crossing, stopping exactly at its west edge.
 def ramp(x,z):return .1425-(x+7.06)*.088
 strip(-7.06,-6,-104.9,-101.8,ramp,'concrete')
 for j in range(8):
  a=-7.06+j*1.06/8
  box(a,a+1.06/8,-104.9,-101.8,ramp(a+.06625,0))
 strip(-6.73,-6.36,-104.64,-102.06,ramp,'amber',.006)
 for j in range(20):
  z=-104.55+j*2.4/19
  for x in (-6.66,-6.54,-6.42):
   strip(x-.022,x+.022,z-.022,z+.022,ramp,'yellow',.009)
 for z in (-104.835,-101.865):
  strip(-7.06,-6.025,z-.052,z+.052,ramp,'stone',.004)
def build():
 m=Model();geometry(m);m.save(KEY,reuse=True)
 if not (D/(KEY+'_lib.json')).exists():write(KEY+'_lib',{'material':read('RS35District_lib')['material']})
if __name__=='__main__':build()
