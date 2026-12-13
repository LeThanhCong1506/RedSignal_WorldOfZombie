"""MCP-only observations and matched views of the north park."""
import sys,time
from studio_v2 import D,Studio,read,write,vec
from round56_studio import photo
from publish import scan,unchanged
from park62_studio import selected

def frames():
    chosen='corridor south park62Pool park62Ribbon park62Sky park62Plan west park62Entry reverse shelter cascade refuge Dusk town'.split()
    return [p for p in selected() if p[0] in chosen]+[
        ('crown',[10.3,1.78,75.92],[-14,315,0]),
        ('gold',[9.24,1.7,80.2],[-23,241,0]),
        ('grass',[16.41,1.55,78.2],[19,115,0]),
        ('flower',[22.82,1.69,84.3],[20,139,0]),
        ('bed',[26.44,1.56,90.04],[18,89,0]),
        ('skyward',[25.53,1.82,86.12],[-24,122,0]),
        ('bank',[14.34,1.74,90.83],[6,211,0]),
        ('court',[9.28,1.7,99.74],[4,77,0]),
        ('rear',[10.08,1.73,109.9],[-12,65,0]),
        ('cross',[-7,1.74,56.4],[2,40,0]),
        ('southWalk',[-5.48,1.8,62.82],[0,71,0]),
        ('hedge',[.13,1.63,63.45],[22,336,0]),
        ('canopy',[3.52,1.73,63.7],[-17,10,0]),
        ('palms',[14,1.74,67.13],[0,95,0]),
        ('southPlan',[5,34,68],[89.99,0,0]),
        ('eastPlan',[26,21,84],[89.99,0,0]),
        ('westPlan',[-11,36,77],[89.99,0,0]),
        ('eastLawn',[30,1.76,74],[-6,254,0]),
        ('palmRoot',[23.63,1.42,83.21],[24,143,0]),
        ('palmLeaf',[17.8,4.82,74.42],[-14,131,0]),
        ('deadwood',[24.12,1.8,67.6],[-18,57,0])]
def matched(s,tag,names=()):
    poses=frames() if tag=='pre' else read('grove63_pre_poses')
    subset=[p for p in poses if not names or p[0] in names]
    assert len(subset)==(len(names) if names else len(poses))
    photo(s,'grove63_'+tag,subset,(1120,700))
def catalog(s):
    supported=s.call('asset-supported-types')
    write('grove63_types',supported)
    for k in ('RS62NorthPark_lib','RS59Airbridge_lib','RS50Leaf_info_material'):
        q=read(k)
        target=q.get('material') or q['id']
        write('grove63_'+k,s.call('asset-get',assetId=target))

def main():
    if not __debug__:raise RuntimeError('Safety checks must be enabled')
    s=Studio();s.prepare();s.resource('game-tools')
    cmd,*args=sys.argv[1:]
    if cmd=='pre':
        catalog(s)
        matched(s,'pre')
    elif cmd=='photos':matched(s,args[0],args[1:])
    else:
        from grove63_mount import perform
        perform(s,cmd,*args)
if __name__=='__main__':main()
