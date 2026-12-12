"""Compare Studio snapshots, sample street/yard interfaces and both walking routes."""
import sys,math,numpy as np
from studio_v2 import read,write
from publish import eq,unchanged,props
from junction_build import preview
import apron_qa as qa
from routes import ROUTES
from junction_yard import CROSS
def test(scene,tag,key='RS49Junction'):
 old={e['id']:e for e in read('junction_before')}
 idx={v['id']:v for v in scene}
 edits=read(key+'_edits')
 assert all(unchanged(idx[i],{**v,**edits.get(i,{})}) for i,v in old.items())
 assert all(eq(idx[i],v) for i,v in old.items() if v.get('scripts') or 'curWeatherPresetID' in v)
 data=qa.setup(scene)
 checks=qa.surfaces(data)
 def heights(pts):return qa.floors(data,np.array(pts))
 # 5 cm grid includes each wheel band, both shoulders and the whole former taper.
 def scan(name,xs,zs,low,high):
  pts=np.stack(np.meshgrid(xs,zs),axis=-1).reshape(-1,2)
  h=heights(pts)
  bad=(h<low)|(h>high)|~np.isfinite(h)
  print(name,len(h),bad.sum(),pts[bad][:2].tolist(),float(h.min()),float(h.max()))
  return dict(samples=len(h),outside=int(bad.sum()),minimum=round(float(h.min()),4),maximum=round(float(h.max()),4))
 road={}
 road['v17']=scan('V17',np.arange(-73.95,-6.2,.05),np.arange(-138.97,-133.02,.05),.061,.113)
 road['north']=scan('north',np.arange(-47.97,-42.02,.05),np.arange(-132.97,-81.02,.05),.106,.113)
 road['west']=scan('west',np.arange(-73.94,-48.03,.05),np.arange(-132.96,-128.76,.05),.11,.19)
 road['east']=scan('east',np.arange(-41.96,-38.39,.05),np.arange(-132.96,-128.76,.05),.11,.19)
 # The 3 cars share one batch, move their tire samples by the actual editor delta.
 cars=[c for c in read('ultra_vehicles')['placements'] if c['road']=='M33']
 from ultra_traffic import _sample
 shift=idx['AEOs7ePY']['position']['x']-old['AEOs7ePY']['position']['x']
 pts=np.concatenate([_sample({**c,'x':c['x']+shift})[-1] for c in cars])
 tyres=heights(pts)
 assert np.max(abs(tyres-.107))<.0005
 assert min(pts[:,0])>-45 and max(pts[:,0])<-42
 raw=qa.audit(scene,qa.QA)
 paths={'ambulance':[(-46.5,-132),(-46.5,-81.6)],
        'turn':[(-42.1,-143.3),(CROSS,-140.65),(CROSS,-114.14),(-39.7,-112.75),(-35,-109.16),(-35,-104.5)],
        'team':[(-42.1,-143.3),(-42.1,-118.45),(-53.13,-118.45),(-53.13,-106.8)],
        'load':[(-42.1,-126),(-24,-126),(-24,-124.3)],
        'crossing':[(CROSS,-140.5),(CROSS,-128)],
        'station':[(-51.1,-104.5),(-40,-104.5),(-35,-104.5)],
        'arrival':[(-42.1,-143.95),(-42.1,-127.35)]}
 extra={}
 for name,path in paths.items():
  for dx in ((0.,-.93,.93) if name=='ambulance' else (0.,-.4,.4)):
   q=qa.track(path,dx,*data,{})
   extra[name+' '+str(dx)]=q
 errors={n:q for n,q in extra.items() if any(q[k] for k in ('unsupported','obstructions','preset_review','high_steps_xz'))}
 print('tracks',len(extra),'failed',list(errors))
 for n,q in errors.items():print(n,str([q[k] for k in ['obstructions','preset_review','high_steps_xz']])[:280])
 print(raw['summary'])
 print('support',[(k,v['below_surface']) for k,v in checks.items() if v['below_surface']])
 out=dict(road=road,tracks=extra,areas=checks,nav=raw['summary'],sight={k:len(v['blockers']) for k,v in raw['beacon'].items()},queue_width=[float(pts[:,0].min()),float(pts[:,0].max())],queue_samples=len(tyres),total=len(scene)-1,building=qa.run(scene)['failed'])
 write(tag,out)
 assert not errors and not out['building']
 assert not any(v['below_surface'] for v in checks.values()) and not any(v['outside'] for v in road.values())
 assert all(not raw['summary'][key] for key in ('unsupported','box_contacts','preset_contacts'))
 assert out['sight']['garage']==out['sight']['merge']==0 and out['sight']['market']>0
 assert not any(q['high_steps_xz'] for r in raw['routes'].values() for q in r['lanes'])
if __name__=='__main__':
 src=sys.argv[1] if len(sys.argv)>1 else 'preview'
 test(preview('RS49Junction') if src=='preview' else read(src),'junction_qa_'+src)
