from studio_v2 import Studio,D,read,write
from round56_studio import photo
import sys

def frames():
    return [
        ('oldD',[14,61,84],[89.99,0,0]),
        ('newD',[25.3,60.1,107.6],[89.99,0,0]),
        ('parkTop',[14,79,84],[89.99,0,0]),
        ('link',[7,108,71],[89.99,0,0]),
        ('town',[50,49,38],[23,328,0]),
        ('balcony',[-9.6,10.14,35.4],[-8,23,0]),
        ('escape',[-8.34,8.2,44.67],[-7,25,0]),
        ('cross',[-7,1.78,47],[4,0,0]),
        ('palm',[-7,1.8,62.6],[4,86,0]),
        ('corridor',[13.95,1.78,64.87],[-4,0,0]),
        ('south',[13.9,1.8,72.43],[2,15,0]),
        ('garden',[1.9,7,69.8],[15,39,0]),
        ('gardenEye',[5.6,1.79,80.34],[4,62,0]),
        ('east',[31.1,1.81,81.6],[4,284,0]),
        ('turn',[14.22,1.89,82.46],[0,26,0]),
        ('gate',[25.3,1.84,93.33],[0,0,0]),
        ('reverse',[25.3,1.86,97.64],[4,203,0]),
        ('district',[49,22,60],[17,306,0]),
        ('west',[3.85,13,112.4],[24,146,0]),
        ('profile',[46,29,63],[-1,334,0]),
        ('roof',[42,43,86],[24,319,0]),
        ('sky',[3,44,85],[22,46,0]),
        ('padEye',[25.3,35.25,115.6],[14,180,0]),
        ('bridge',[52,43,73],[29,314,0]),
        ('approach',[25.3,1.79,98.98],[2,0,0]),
        ('cabin',[25.3,1.88,110.66],[1,0,0]),
        ('exit',[25.3,35.19,117.51],[7,180,0]),
        ('door',[25.3,35.28,111.82],[3,0,0]),
        ('north',[25.3,1.92,117.8],[-21,180,0]),
        ('street',[38.64,1.73,96.7],[-9,301,0])]
def details():
    import park62_garden as garden, park62_pad as pad
    return [(k,*v) for k,v in garden.views().items()]+pad.views()+[
        ('shelter',[6.23,1.8,96.51],[1,24,0]),('desk',[19.26,1.83,103.49],[3,271,0]),
        ('shelterTop',[6,17,88],[34,14,0]),('towerView',[-1,17,58],[4,28,0]),
        ('plaza',[6,2,111],[4,131,0])]
def selected():
    names=('corridor south park62Plan oldD west town parkTop link towerView park62Sky garden '
           'park62Entry park62Ribbon park62Pool reverse gate street shelter plaza approach '
           'cabin exit roof padHigh62').split()
    by={f[0]:f for f in frames()+details()}
    return [by[n] for n in names]+[
        ('allRoute',[8,164,72],[89.99,0,0]),('return',[32.19,1.82,108.47],[7,178,0]),
        ('cascade',[5.49,9.58,67.26],[17,35,0]),('Dusk',[14.41,1.78,76.9],[3,27,0]),
        ('refuge',[18,2.42,77],[3,350,0])]
def main():
    if not __debug__:raise RuntimeError('asserts required')
    cmd,*args=sys.argv[1:]
    write('park62_last_list',selected())
    s=Studio();s.prepare();s.resource('game-tools')
    if cmd=='before':
        print(s.call('scene-ground-info'),flush=True)
        write('park62_schema',s.call('entity-type-schemas-get',entityType='MeshEntity'))
        return photo(s,'park62_pre',frames(),(1120,700))
    if cmd=='extra':
        return photo(s,'park62_extra',details(),(1120,700))
    from park62_mount import perform
    perform(s,cmd,*args)
if __name__=='__main__':main()
