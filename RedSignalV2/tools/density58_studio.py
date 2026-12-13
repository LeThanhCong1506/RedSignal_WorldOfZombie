"""Only use the project MCP, with reversible camera surveys and explicit scene readback."""
from studio_v2 import D,read,write,vec
from publish import scan,eq,unchanged
from round56_studio import photo
import time
def angles():
    return [
    ('turn06',[-44.46,1.88,-73.32],[7,344,0]),
    ('bar06',[-44.35,1.82,-33.83],[6,344,0]),
    ('cross10',[-17.8,1.78,-49.77],[7,70,0]),
    ('grocer09',[-72.62,1.86,-76.9],[7,104,0]),
    ('park11',[8.74,1.82,14.03],[7,110,0]),
    ('yard18',[-132.38,1.79,14.68],[6,117,0]),
    ('north04',[-55.72,1.88,157.81],[7,245,0]),
    ('south11',[41.64,1.71,-124.3],[6,19,0]),
    ('canal26',[-167.01,1.85,13.32],[7,65,0]),
    ('night23',[119.7,1.8,-78.91],[8,79,0]),
    ('station33',[134.42,1.81,120],[7,291,0]),
    ('wide10',[-9,21,-49],[89.995,0,0]),
    ('wide11',[15.7,24.5,14],[89.995,0,0]),
    ('wide06',[-45.14,20.1,-64],[89.995,0,0]),
    ('wide04',[-61,22.2,155],[89.995,0,0]),
    ('wide33',[122,23.1,122],[89.995,0,0])]
def stills(s,tag):
    photo(s,'density58_'+tag,angles(),(1024,680))
    photo(s,'density58_'+tag+'_roads',read('all57_road_poses'),(608,408))
def run(s,cmd,*args):
    if cmd=='pre':
        baseline=read('density58_before')
        assert len(baseline)==2245
        s.resource('game-tools')
        write('density58_log_pre',{k:s.call('game-console-get-logs',category=k,type='error',limit=100) for k in ('editor','resource','server','client','build')})
        return stills(s,cmd)
    if cmd=='post':return stills(s,cmd)
    if cmd in ('items_pre','items_post'):
        return photo(s,'density58_'+cmd,read('density58_close'),(950,630))
    from density58_install import apply
    return apply(s,cmd,*args)
