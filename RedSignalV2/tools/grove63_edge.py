"""Second pass. Split the long edges seen from below without transparent cards."""
from math import cos,sin,tau
from random import Random
from unittest.mock import patch
from tempfile import TemporaryDirectory
import numpy as np
from pathlib import Path
from studio_v2 import D,read,write
from geometry import unit,orient,export,xyz
from grove63_build import KEY, BASE, GROUPS, assemble, compact, flora, atlas
import grove63_perennials as beds
from grove63_snag import snag
from grove63_trees import UP,radial,tuft,blade

REV='RS63Boughs'

def margin(m,r,point,scale,theta,palette):
    # Retain the deterministic seed stream and branch layout of the pilot.
    start=len(m.faces[m.k])
    tuft(m,r,point,scale,theta,palette)
    del m.faces[m.k][start:]
    rng=Random(round(15583*theta+33607*point[0]+point[2]*1917))
    x,y,z,h,t=flora.TREES[-1]
    axis=np.asarray(point)-[x,point[1],z]
    outer=unit(axis) if np.linalg.norm(axis)>.14 else radial(theta)
    n=9
    a0=rng.uniform(0,tau)
    rows=[];ns=[]
    # Stagger latitudes by half a facet and curve the base into a shallow cup.
    for j,(rad,alt) in enumerate([(.715,-.572),(1.,.026),(.743,.628)]):
        row=[];norm=[]
        for i in range(n):
            a=a0+tau/n*(i+.439*j+rng.uniform(-.105,.105))
            wave=.099*cos(a*3+theta)+.042*sin(2*a+.5)
            u=radial(a)
            offset=u*(rad+wave+rng.uniform(-.054,.055))+UP*(alt+rng.uniform(-.117,.124))
            row.append(point+scale*offset)
            norm.append(unit(u*rad+UP*alt*1.16))
        rows.append(row);ns.append(norm)
    low=point-UP*scale[1]*.872
    high=point+(UP+outer*.143)*scale
    for i in range(n):
        j=(i+1)%n
        m.quad([low,rows[0][j],rows[0][i]],palette[0],-UP,[-UP,ns[0][j],ns[0][i]])
        for k in range(2):
            a,b=rows[k:k+2];u,v=ns[k:k+2]
            ink=palette[1] if k else rng.choice(palette[:2])
            m.quad([a[i],a[j],b[j],b[i]],ink,u[i]+v[j],[u[i],u[j],v[j],v[i]])
        m.quad([rows[2][i],rows[2][j],high],rng.choice(palette[1:3]),UP,[ns[2][i],ns[2][j],UP])
        # No layered leaves deep inside the crown. At exposed corners,
        # overlap curled sprays, a short pendulous leaf and a counterleaf.
        if ns[1][i]@outer<-.43 and point[1]<y+.84*h:continue
        size=min(1.,scale[0]*1.29)
        for k in (0,1,2):
            if k==2 and (i%2 or ns[1][i]@outer<0):continue
            normal=ns[k][i]
            side=unit(np.cross(normal,UP))
            root=rows[k][i]-.034*normal
            axis=unit(ns[1][i]+side*rng.uniform(-.72,.72))
            length=rng.uniform(.205,.403)*size
            dy=(rng.uniform(-.233,-.055) if k==0 else rng.uniform(-.17,.24))*size
            mid=root+axis*length*.546+UP*(dy*.47+.044)
            wide=unit(side+UP*rng.uniform(-.83,1.12))*length*.41
            end=root+axis*length+UP*dy
            m.quad([root,mid-wide,end,mid+wide-UP*.048],palette[min(k,1)],normal)
            a=unit(axis+side*(.69 if i%2 else -.82))
            blade(m,mid,a,length*.645,length*.206,dy*.62-.039,palette[rng.choice((3,4))],normal)
            if k==1:
                blade(m,mid+axis*.016,unit(axis-side*.77),length*.847,length*.239,
                      dy*.53+.017,palette[1],normal)

def blossom(m,r,p,direction,radius,tone):
    normal=unit(UP*r.uniform(.55,1.28)+direction)
    u=unit(np.cross(normal,UP))
    v=np.cross(normal,u)
    n={'ivory':7,'lilac':5,'coral':6}[tone]
    start=r.random()*tau
    radius*=1.16
    for i in range(n):
        a=tau*i/n+start
        d=cos(a)*u+sin(a)*v
        w=(-sin(a)*u+cos(a)*v)*radius*sin(tau/(2*n))
        tip=p+radius*(d*r.uniform(.88,1.06)+normal*r.uniform(.19,.45))
        neck=p+.07*radius*d
        l=tip-.22*radius*d-w*.83
        h=tip-.18*radius*d+w*.84
        # Concave cup and rounded end with the same seed sequence as the pilot.
        m.quad([neck-w*.23,l,h,neck+w*.23],tone,normal)
        m.quad([l,tip,h],tone,normal)
    a,b=u*radius*.231,v*radius*.231
    m.quad([p-a-b,p+a-b,p+a+b,p-a+b],'pollen',normal)

def ground(m,stats):
    r=Random(6377)
    for key,idx,x,y,z,w,d,yaw,v in stats['beds']:
        m.group(key,xyz(m.groups[key],'pos'))
        short,long=sorted((w,d))
        transform=orient(yaw+(90 if w>d else 0))
        base=np.array([x,y,z])
        for i in range(round(long*2.5)):
            side=1 if i%2 else -1
            root=base+transform@[side*short*r.uniform(.31,.416),.006,r.uniform(-.44,.44)*long]
            blade(m,root,transform@[-.36*side,0,r.choice((-1,1))],.115,.036,.008,
                  r.choice(('dry','fern','fire','gold') if v==2 else ('elm','dry','fern')),UP)
            if i%3:continue
            for j in range(4):
                f=transform@[-.12*side,0,r.uniform(-1,1)]
                mid=root+UP*r.uniform(.065,.125)+f*.05
                width=transform@[.016,0,.004]
                m.quad([root-width-UP*.022,root+width-UP*.022,mid+f*.083+UP*r.uniform(.03,.08)],
                       r.choice(('fern','stalk','blade2','blade')))
    # Only lawn wells, never the five curb palms. Ground here is at 15 mm.
    for key,x,z in [('Garden59',23.2,70.15),('Garden62East',25.15,81.15),
                    ('Garden59',-20.05,76.05),('Garden59',-20.4,82.15)]:
        m.group(key,xyz(m.groups[key],'pos'))
        base=np.array([x,.015,z])
        a=r.random()*tau
        for j in range(10):
            a+=r.uniform(.32,.76)
            p=base+radial(a)*r.uniform(.37,.554)
            if j in (1,2,6,7):
                beds._sedge(m,r,p-UP*.008,.186,a)
            elif j in (0,5,8):beds._rosette(m,r,p-UP*.008,.199,a,0)
            for k in range(3):
                q=base+radial(a+r.uniform(-.32,.32))*r.uniform(.372,.61)+UP*.007
                blade(m,q,radial(a+r.uniform(1.3,2.52)),r.uniform(.073,.175),.031,.009,
                      r.choice(('palmDry','elm','dry','wine')),UP)

def revised():
    with patch.object(flora,'tuft',margin),patch.object(beds,'_floret',blossom):
        m,st=assemble(read(BASE))
    m.groups.pop('Palm63')
    m.faces.pop('Palm63')
    ground(m,st)
    snag(m)
    return m,st

def generate():
    assert not (D/(REV+'_lib.json')).exists()
    m,stats=revised()
    assert set(m.groups)==set(GROUPS)|{'Snag63'}
    used={k for faces in m.faces.values() for _,k,_ in faces}
    def uv(signs,path):
        with TemporaryDirectory(dir=D) as tmp:
            p=Path(tmp)/'match.png'
            rects=atlas.build(used|{'nut','palmDry','palm2','palmBark','palm'},signs,p)
            assert p.read_bytes()==(D/(KEY+'.png')).read_bytes()
            return rects
    for g,fs in m.faces.items():
        for vs,k,norm in fs:
            assert np.isfinite(vs).all() and np.allclose(np.linalg.norm(norm,axis=1),1,atol=.0001)
            for i in range(1,len(vs)-1):
                assert np.linalg.norm(np.cross(vs[i]-vs[0],vs[i+1]-vs[0]))>1.e-7,(g,k)
    m.save(REV,atlas_fn=uv)
    counts,data=compact(D/(REV+'.obj'))
    src=D/(REV+'_welded.obj')
    src.write_text(data,encoding='ascii')
    export(src,D/(REV+'.fbx'))
    write(REV,[dict(q,triangles=counts[q['name']]['after']) for q in read(REV)])
    stats['compact']=counts
    stats['flowers']=sum(ink=='pollen' for fs in m.faces.values() for _,ink,_ in fs)
    assert stats['flowers']==172
    assert stats['trees']==read('grove63_stats')['trees']
    write('grove63_edge',stats)
    print(counts,flush=True)
if __name__=='__main__':generate()
