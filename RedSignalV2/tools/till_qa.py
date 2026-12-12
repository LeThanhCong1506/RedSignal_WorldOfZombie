"""Check Studio-reported extents after yaw, attachment, and pedestrian floor clearance."""
import sys
import numpy as np
import apron_qa as qa
from studio_v2 import read,write
from navigation import rotation,v
from publish import eq,unchanged
from till_build import KEY,RETAIL,POS,DESK

def world(e,b):
 r=rotation(e['rotation'])
 center=v(e['position'])+r@v(b['center'])
 size=abs(r)@v(b['extents'])
 return center-size,center+size

def test(tag):
 scene=read('till_'+tag)
 old={e['id']:e for e in read('till_before')}
 now={e['id']:e for e in scene}
 assert set(old)==set(now)
 changed=[i for i,e in old.items() if not unchanged(now[i],e)]
 assert set(changed)==set(read(KEY+'_edits'))|set(read(KEY+'_mapping'))
 assert all(eq(now[i],e) for i,e in old.items() if e.get('scripts'))
 bs=read('till_'+tag+'_bounds')
 spans={i:world(now[i],b) for i,b in bs.items()}
 a,b=spans[DESK]
 c,d=spans[POS]
 f=read('till_fit')
 assert abs(f['top']-b[1]-.024)<.0002 and abs(c[1]-f['top'])<.0002
 assert c[0]>f['x']-.165 and d[0]<f['x']+.14
 assert c[2]>f['z']-.446 and d[2]<f['z']+.49
 assert len(f['packets'])==5
 tray=[f['x']-.349,f['x']+.095,f['z']-1.504,f['z']-.446]
 assert a[0]<tray[0]<tray[1]<b[0] and a[2]<tray[2]<tray[3]<b[2]
 last=tray[2]+.02
 for x,y,z,h in f['packets']:
  assert tray[0]<x-.094<x+.094<tray[1] and last<z-.081<z+.081<tray[3]-.02
  assert abs(y-f['top']-.04)<.0001
  last=z+.081
 extra=now[RETAIL]['colliders'][1]
 center=v(now[RETAIL]['position'])+v(extra['position'])
 half=v(extra['size'])/2
 assert extra['enable'] and np.allclose(center-half,[a[0],.2,b[2]],atol=.0002)
 assert np.allclose(center+half,[b[0],f['top'],f['rack_end']],atol=.0002)
 bins={}
 for i in read(KEY+'_edits'):
  if i==POS:continue
  lo,hi=spans[i]
  print(i,lo.round(4),hi.round(4))
  assert abs(lo[1]-.2)<.0002
  if now[i]['name']=='Stock aisle':assert lo[0]>-24.675 and hi[0]<-23.901
  if i=='DfJ6DCt9':assert lo[0]>-18.55 and hi[0]<-17.56
  bins[i]=[lo.round(5).tolist(),hi.round(5).tolist()]
 data=qa.setup(scene)
 paths={'through':[(-20.9,-102),(-20.9,-83.5)],
        'register':[(-20.8,-99.2),(-19.5,-98.4),(-19.5,-95.2),(-20.9,-93.7)],
        'stock':[(-20.9,-86.4),(-22.9,-88),(-22.9,-98.3),(-20.9,-99.3)],
        'return':[(-20.9,-83.5),(-20.9,-102)]}
 lanes={name+'_'+str(off):qa.track(path,off,*data,{}) for name,path in paths.items() for off in (-.35,0,.35)}
 bad={k:l for k,l in lanes.items() if any(l[c] for c in ('unsupported','high_steps_xz','obstructions','preset_review'))}
 print('local',sum(l['samples'] for l in lanes.values()),'review',str(bad)[:590])
 team=qa.audit(scene,qa.QA)['summary']; buildings=qa.run(scene)
 print(team,'interiors',len(buildings['checks']),buildings['failed'])
 out=dict(objects=len(now),edited=changed,terminal_gap_mm=round(float((c[1]-f['top'])*1000),4),
  display_xz=tray,cartons=bins,local=lanes,failed=list(bad),routes=team,
  building_checks=len(buildings['checks']),building_failures=buildings['failed'])
 write('till_qa_'+tag,out)
 assert not bad and not buildings['failed']
 assert not any(team[k] for k in ('unsupported','box_contacts','preset_contacts'))
if __name__=='__main__':test(sys.argv[1])
