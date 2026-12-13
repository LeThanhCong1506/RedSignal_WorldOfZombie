"""Read back independently of the publisher, and compare repeatable camera pairs."""
from studio_v2 import read,write,D
from compact61_mount import verify,old,sources,options
from route60_check import audit
from collections import Counter
from PIL import Image
import numpy as np,sys

def references():
    entries={}
    for tag in ('route60_applied','route60_after','route60_repeat','compact61_pre'):
        for name,p,a in read(tag+'_poses'):
            entries[name]=[tag,p,a]
    return entries

def quality(a,b):
    with Image.open(a) as left,Image.open(b) as right:
        assert left.size==right.size==(1152,720)
        x,y=[np.array(im.convert('RGB'),dtype=float) for im in (left,right)]
    # SSIM on 8 x 8 luma tiles with a separate colour-distance check.
    u,v=[(im@[.299,.587,.114]).reshape(90,8,144,8).transpose(0,2,1,3).reshape(90,144,64) for im in (x,y)]
    p,q=u.mean(2),v.mean(2)
    c=(u*v).mean(2)-p*q
    lum=(2*p*q+6.5025)/(p*p+q*q+6.5025)
    contrast=(2*c+58.5225)/(u.var(2)+v.var(2)+58.5225)
    diff=abs(x-y)
    return dict(luma_ssim=round(float((lum*contrast).mean()),6),
                mean_rgb_difference=round(float(diff.mean()),4),
                changed_over_32_pct=round(float(100*(diff.max(2)>32).mean()),4))

def photos(repeat=False):
    ref=references()
    poses=read('compact61_post_poses')
    assert len(poses)==len(set(q[0] for q in poses))==30
    last={k:(p,a) for k,p,a in read('compact61_confirm_poses')} if repeat else {}
    comparisons={}
    for k,p,a in poses:
        source,x,y=ref[k]
        assert x==p and y==a
        if k in last:assert last[k]==(p,a)
        dst='compact61_confirm' if k in last else 'compact61_post'
        row=quality(D/source/(k+'.png'),D/dst/(k+'.png'))
        comparisons[k]=dict(row,before=source,after=dst,pose=[p,a])
    print('Lowest',sorted([(v['luma_ssim'],k) for k,v in comparisons.items()])[:8],
          'max changed %',max(v['changed_over_32_pct'] for v in comparisons.values()))
    write('compact61_comparisons'+('_final' if repeat else ''),comparisons)
    return comparisons

def validate(tag):
    live=read(tag)
    stage='clean' if tag=='compact61_final' else 'ready'
    info=verify({e['id']:e for e in live},stage)
    report=audit(live)
    report['static']=info
    report['active'][0]=len(list(active_list(list(old().values()))))
    report['entities'][0]=len(old())
    report['build']=read(tag+'_build')['success']
    report['errors']={k:len(v) for k,v in read(tag+'_logs').items()}
    report['logs_with_cost_keyword']=len(read(tag+'_cost'))
    print('Build and errors',report['build'],report['errors'])
    assert report['build'] and not any(report['errors'].values())
    write(tag+'_audit',report)
    return report

from navigation import active_list
if __name__=='__main__':
    for name in sys.argv[1:]:
        if name in ('photos','confirm'):photos(name=='confirm')
        else:validate('compact61_'+name)
