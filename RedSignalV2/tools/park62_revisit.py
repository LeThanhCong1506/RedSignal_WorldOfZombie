"""Wait for the current Studio preview to rebuild spatial data, preserving the user's pose."""
from studio_v2 import Studio,D,read,write
from park62_mount import verify,scan,photo
from park62_finish import raytest,KEY
from publish import eq,unchanged
import time

def survey(s):
    spots=[dict(x=a,z=b) for a,b in [(25.3,107.6),(14,76),(18,81.4),(25.3,94),(-10.3,31.6),(-7,52)]]
    hits=s.call('scene-ground-height',points=spots)['results']
    print([(q.get('hitName'),q.get('y')) for q in hits],flush=True)
    return sum(q['hit'] for q in hits),sum('Garden62Walk' in q['hitName'] for q in hits)

def inspect(s):
    original=s.call('camera-get-state')
    try:
        if survey(s)[0]==0:
            print(s.call('camera-reset',sceneId=s.id),flush=True)
            print(s.call('asset-open',assetId=read('active')['assetPath']),flush=True)
            time.sleep(3)
        if survey(s)[0]==0:
            e=next(e for e in read('park62_final') if e['name']==KEY+' Pad62')
            assert unchanged(s.call('asset-entity-get',assetId=s.id,entityId=e['id']),e)
            try:s.update([e['id']],ActiveSelf=False)
            finally:s.update([e['id']],ActiveSelf=True,visible=True)
            time.sleep(2)
            verify(scan(s,'park62_view_sync'))
            s.save()
        return survey(s)
    finally:s.call('camera-set-state',**original)

def capture(s):
    assert not raytest(s,'final')
    verify(scan(s,'park62_lastcheck'))
    photo(s,'park62_last',read('park62_last_list'),(1120,700))

if __name__=='__main__':
    s=Studio();s.prepare();s.resource('game-tools')
    n,w=inspect(s)
    if n==6 and w==3:capture(s)
    else:
        print(str(s.call('game-console-get-logs',type='error',limit=3))[:330])
        photo(s,'park62_review',[v for v in read('park62_last_list') if v[0] in ('corridor','town')],(1120,700))
