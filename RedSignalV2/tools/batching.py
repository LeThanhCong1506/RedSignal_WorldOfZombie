"""Combine independent, script-free primitives spatially. Keep native materials."""
from studio_v2 import read,write,vec
from geometry import Model,xyz
from collections import defaultdict
import numpy as np,math
def pack(a,skip=(),name='RS35Static'):
 ids={e['id']:e for e in a}
 parents={e.get('parentId') for e in a}
 groups=defaultdict(list)
 for e in a:
  if e['id'] in skip or e['id'] in parents or not e.get('ActiveSelf') or not e.get('visible') or 'Box001.' not in e.get('mesh',''):continue
  if len(e.get('materials',[]))!=1 or not e['materials'][0] or e.get('scripts') or e.get('isTrigger') or e.get('physicalLayer') or e.get('VisibilityLayer'):continue
  x,y,z=xyz(e);rx,ry,rz=xyz(e,'rotation');s=xyz(e,'scale')
  if min(s)<=0 or max(s)>65 or abs(rx)+abs(rz)>.001:continue
  col=e.get('colliders',[])
  if col and (not e['collidable'] or len(col)!=1 or col[0]['colliderType']!='Box' or xyz(col[0])!=(0,0,0) or xyz(col[0],'rotation')!=(0,0,0) or xyz(col[0],'size')!=(1,1,1) or not col[0]['enable']):continue
  parent=ids[e['parentId']]
  if parent['entityType'] not in ('Scene','EmptyEntity'):continue
  p=parent
  while p['entityType']!='Scene':
   if not p.get('ActiveSelf') or p.get('scripts') or xyz(p)!=(0,0,0) or xyz(p,'scale')!=(1,1,1) or xyz(p,'rotation')!=(0,0,0):break
   p=ids[p['parentId']]
  if p['entityType']!='Scene':continue
  if name=='RS35Static':
   if (-105<x<8 and -175<z<-33) or (2<x<30 and 62<z<103) or (141<x<168 and -2<z<30):continue
   if any(k in e['name'].lower() for k in ['breaker','gate sign','shutter','antenna','signal mast','sign face','printed','relay','upper information','switch','street fascia','office night','wayfinding','landing right turn']):continue
   if parent['name'].startswith(('Urban Street Grid','QA02','Intersection','Pedestrian','B Evacuation Avenue','Evacuation Street','RS28','District Route','M1 Security','North Park')):continue
  tile=68 if y<14 else 96
  groups[e['materials'][0],math.floor((x+tile*.55)/tile),math.floor((z+tile*.25)/tile),y>=14].append(e)
 m=Model();replaces={}
 for k,ls in groups.items():
  if len(ls)<3:continue
  for lo in range(0,len(ls),24):
   g=ls[lo:lo+24]
   if len(g)<2:continue
   label=('St' if name=='RS35Static' else 'Gr')+'%03d'%len(m.groups)
   pts=np.array([xyz(e) for e in g]);center=(pts.min(axis=0)+pts.max(axis=0))/2
   m.group(label,center,k[0]);replaces[label]=[e['id'] for e in g]
   for e in g:
    pos=xyz(e);size=xyz(e,'scale');yaw=xyz(e,'rotation')[1]
    m.box(pos,size,'static',yaw)
    if e.get('colliders'):m.collision(pos,size,yaw)
 print('sources',sum(map(len,replaces.values())), 'groups',len(replaces))
 write(name+'_sources',replaces);m.save(name)
if __name__=='__main__':pack(read('baseline'))
