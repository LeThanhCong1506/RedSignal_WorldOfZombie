"""One material with padded tile UVs. Measurements use the last MCP scene snapshot."""
from studio_v2 import D,read,write,vec
from geometry import Model
from round56_studio import KEY,PATCH,LIGHT
from outbreak_surface import atlas
from PIL import Image, ImageDraw
import sys,numpy as np
from navigation import audit,QA
from buildings_qa import run
from publish import unchanged
from apron_qa import setup,floors
import round56_incidents

def sheets(m):
    used={key for faces in m.faces.values() for pts,key,normals in faces}
    def pack(labels,path):
        uv=atlas(labels,path)
        with Image.open(path) as src: im=src.copy()
        rng=np.random.default_rng(8147)
        def texture(n):
            return np.asarray(Image.fromarray(rng.standard_normal((n,n)).astype('f')).resize((256,256),Image.Resampling.BICUBIC))
        y,x=np.indices((256,256))
        for key,old,color,n in [('aggregate','ceiling',[113,113,107],2),('paving','tile',[155,152,143],4)]:
            assert old not in used
            l,b,r,t=uv.pop(old);uv[key]=(l,b,r,t)
            grit=texture(256)*7+texture(29)*3+texture(122)*4+texture(8)*5+texture(3)*3
            u=(x-5)*n%246;v=(y-5)*n%246
            joint=np.minimum(np.minimum(u,246-u),np.minimum(v,246-v))
            grit+=np.where(joint<n*.89,-36,np.where((u<1.69*n)|(v<1.69*n),12,0))
            grit-=np.exp(-joint/18)*12
            grit-=np.maximum(0,texture(6)+texture(19)*.37-1.06)*24
            tile=Image.fromarray(np.clip(color+grit[:,:,None],0,255).astype('uint8'))
            d=ImageDraw.Draw(tile,'RGBA')
            for i in range(117):
                a,c=rng.integers(0,256,2);d.line((a,c,a+int(i%4),c+1),(43,39,34,78),1)
            for a,c in ((66,188),(126,67),(189,128)):
                for i in range(13):
                    z=a+int(rng.integers(0,5));k=c+int(rng.integers(-3,3))
                    d.line((a,c,z,k),(49,41,39,109),1)
                    a,c=z,k
            im.paste(tile,(round(2048*l)-5,round(2048*(1-t))-5))
        im.save(path)
        return uv
    return pack

def build():
    import round56_east,round56_perimeter,round56_west,round56_gate,round56_courts,round56_curb
    m=Model();scene=read('district56_before');support=setup(scene)
    for module in (round56_west,round56_east,round56_perimeter,round56_gate,round56_courts,round56_curb,round56_incidents):
        module.build(m,scene)
    print('district',len(m.groups),len(m.signs),flush=True)
    tests={}
    for k,grp in m.groups.items():
        vs=np.concatenate([v for v,key,n in m.faces[k]])+np.array([grp['pos'][u] for u in 'xyz'])
        vs=np.unique(vs[vs[:,1]<.215].round(5),axis=0)
        if not len(vs):continue
        diff=vs[:,1]-floors(support,vs[:,::2])
        errors=(diff<-.009)|(diff>.119)
        tests[k]=dict(vertices=len(vs),min_gap=round(float(diff.min()),5),suspect=int(errors.sum()))
        if any(errors):print(k,int(errors.sum()),vs[errors][:1],diff[errors][:1])
    write('district56_low',tests)
    m.save(KEY,atlas_fn=sheets(m))

def check(tag):
    base=read('district56_before');rows=read(KEY)
    patch=PATCH
    if tag in ('final','second','release'):
        patch={**PATCH,**LIGHT}
        rows=rows+read('RS56Returns')
        if tag=='release':rows+=read('RS56Canopy')
    expect=[dict(b,**patch.get(b['id'],{})) for b in base]
    data=expect+[dict(id='mock_'+q['name'],entityType='MeshEntity',name=KEY+' '+q['name'],position=q['pos'],
          rotation=vec(0,0,0),scale=vec(1,1,1),ActiveSelf=True,visible=True,colliders=q['colliders'],
          collidable=bool(q['colliders'])) for q in rows] if tag=='preview' else read('district56_'+tag)
    now={b['id']:b for b in data}
    assert len(data)==len(base)+len(rows)
    assert all(unchanged(now[b['id']],b) for b in expect)
    a=audit(data,QA);b=run(data);v=a['summary'];fails=[]
    if any(v[k] for k in ('unsupported','box_contacts','preset_contacts')) or b['failed']:fails.append('path')
    if any(lane['high_steps_xz'] for r in a['routes'].values() for lane in r['lanes']):fails.append('step')
    if any(a['beacon'][k]['blockers'] for k in ('garage','merge')) or not a['beacon']['market']['blockers']:fails.append('sight')
    out=dict(entities=len(data),navigation=v,buildings=len(b['checks']),issues=b['failed'],failed=fails,
         beacon={k:len(u['blockers']) for k,u in a['beacon'].items()},meshes=len(rows),signs=len(read(KEY+'_signs')),
         low_vertices=read('district56_low'),triangles=sum(q['triangles'] for q in rows),colliders=sum(len(q['colliders']) for q in rows))
    print(v,'buildings',len(b['checks']),b['failed'],'failed',fails,flush=True)
    _,out['fleet'],issues=round56_incidents.calculate(data)
    assert not issues,issues
    write('district56_qa_'+tag,out)
    assert not fails
if __name__=='__main__':
    tag=sys.argv[1]
    if tag=='preview':build()
    check(tag)
