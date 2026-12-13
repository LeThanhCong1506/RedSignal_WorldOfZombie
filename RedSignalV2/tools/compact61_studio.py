"""Only Studio operations. Camera bookmarks are restored even if a capture fails."""
import sys
from studio_v2 import Studio,D,read,write
from round56_studio import photo
from publish import scan,unchanged

def views():
    extra='A_bay A_aid A_dispatch B_register B_shelves B_receive C_triage C_duty D_landing C_breaker D_exit Tower_desk'.split()
    rows=[q for q in read('all57_pre_poses') if q[0] in extra]
    rows+= [('station',[139.5,1.88,14.04],[2,89,0]),('eastRoof',[140,48,4],[89.98,0,0]),
            ('parkWide',[0,85,53],[89.98,0,0]),('district',[-14,253,-15],[89.99,0,0])]
    assert len(rows)==16
    return rows
def main():
    if not __debug__:raise RuntimeError('Run with verification')
    cmd,*args=sys.argv[1:]
    s=Studio()
    s.prepare()
    s.resource('game-tools')
    if cmd=='before':
        snap=scan(s,'compact61_before')
        assert len(snap)==2302 and all(unchanged(snap[e['id']],e) for e in read('route60_final'))
        schema=s.call('entity-type-schemas-get',entityType='MeshEntity')
        write('compact61_schema',schema)
        assert 'ClassicBatch' in str(schema)
        write('compact61_cost_before',s.call('game-console-get-logs',keyword='Cost',limit=40))
        photo(s,'compact61_pre',views(),(1152,720))
    else:
        from compact61_mount import perform
        perform(s,cmd,*args)
if __name__=='__main__':main()
