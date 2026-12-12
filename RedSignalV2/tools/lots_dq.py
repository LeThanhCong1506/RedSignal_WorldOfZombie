"""Street-level architecture on existing masonry block DQ towers.

Match the glazed face of each plinth. Do not touch its colliders or the
occupied tower above. Seven existing lobbies already have doors and awnings.
"""
import re
from geometry import xyz
from navigation import active_list


# Signed front direction along Z, street address, finish, existing canopy
# height and width in metres. Station headhouse is a separate mission site.
FRONT = {
    'Civic Archive': (1, 32, 'green', 3.20, 7.347),
    'Exchange': (-1, 57, 'amber', 3.70, 8.40),
    'Telecom': (1, 58, 'blue', 3.50, 7.70),
    'Eastgate Offices': (-1, 73, 'red', 3.15, 6.20),
    'Insurance House': (1, 74, 'green', 3.40, 6.40),
    'Herald': (-1, 31, 'red', 3.10, 4.991),
    'Westgate': (-1, 15, 'blue', 3.20, 7.20),
    'West Annex': (-1, 11, 'green', 0, 5.4),
    'Municipal Works': (-1, 17, 'amber', 0, 6.3),
    'Technical College': (-1, 13, 'blue', 0, 6.5),
    'Civic Hall': (-1, 21, 'green', 0, 6.9),
    'Freight House': (-1, 48, 'red', 0, 6.1),
    'Transit Works': (-1, 56, 'amber', 0, 5.1),
    'Waterworks': (-1, 65, 'blue', 0, 6.5),
    'Transit hotel': (-1, 91, 'green', 0, 7.2),
    'Depot offices': (1, 92, 'amber', 0, 5.8),
    'East rail terminus': (-1, 94, 'blue', 0, 4.9),
    'Western Post': (-1, 5, 'red', 0, 6.4),
    'West warehouses': (1, 6, 'amber', 0, 6.7),
    'West infirmary': (-1, 8, 'green', 0, 6.2),
    'Northwest court': (-1, 19, 'blue', 0, 5.5),
    'North printing works': (-1, 29, 'red', 0, 6.9),
    'North apartments': (-1, 63, 'green', 0, 5.7),
    'North studios': (-1, 71, 'amber', 0, 6.3),
}
ZONES = {'West':(-114,4,-7), 'Park':(-54,4,68), 'North':(71,4,107),
         'Civic':(25,5,15), 'Exchange':(72,5,15), 'Rail':(129,4,4)}
SHUTTER = {'Freight House','West warehouses','Municipal Works','Transit Works',
           'North printing works','Waterworks','East rail terminus'}


def identify(scene):
    result = {}
    for e in active_list(scene):
        found = re.fullmatch(r'DQ (.+) (podium|A) facade', e['name'])
        if not found or found[1]=='Station headhouse':
            continue
        name=found[1]
        assert name in FRONT and name not in result and e['visible']
        assert 'Box001.' in e['mesh'] and xyz(e,'rotation')[1] in (0,180)
        assert e['collidable'] and len(e['colliders'])<=1
        result[name]=e
    assert result.keys()==FRONT.keys()
    return result


def address(flat, center, y, depth, number):
    # Two small, high-contrast enamel numerals, using only the shared palette.
    lit=('abcdef','bc','abdeg','abcdg','bcfg','acdfg','acdefg','abc',
         'abcdefg','abcdfg')
    for side,digit in zip((-1,1),f'{number:02}'):
        k=center+side*.117
        for segment in lit[int(digit)]:
            if segment in 'agd':
                t={'a':.153,'g':0,'d':-.153}[segment]
                flat(k,y+t,depth,.163,.030,'ivory')
            else:
                flat(k+(.069 if segment in 'bc' else -.069),
                     y+(.076 if segment in 'bf' else -.076),depth,.029,.117,'ivory')


def street(m,name,e):
    outward,number,accent,old,width=FRONT[name]
    x,cy,z=xyz(e)
    w,h,d=xyz(e,'scale')
    cap=cy+h*.5
    industrial=name in SHUTTER
    # Keep entrances clear of the lamp at (-29.8342, 58.5) by moving this
    # portal off centre. The public hall also stands on the lower park grade.
    shift=-3.91 if name=='Civic Hall' else 0
    if shift:
        m.box((x,.043,z),(w+.087,.194,d+.073),'stone')
    # Local positive U always runs to the right for a pedestrian facing the door.
    def p(u,y,r):
        return (x-outward*(u+shift),y,z+outward*(d*.5+r))
    def block(u,y,r,l,a,b,key):
        m.box(p(u,y,r),(l,a,b),key)
    def flat(u,y,r,l,a,key):
        m.quad([p(u+i*.5*l,y+j*.5*a,r) for i,j in
                ((-1,-1),(1,-1),(1,1),(-1,1))],key,(0,0,outward))
    finish='metal' if industrial else ('stone' if accent in ('blue','green') else 'trim')
    canopy=old or (3.38 if industrial else 3.15)
    half=1.61 if industrial else 1.26
    if not old:
        depth={'Depot offices':.97,'West Annex':.884}.get(name,1.4 if industrial else 1.21)
        block(0,canopy,depth/2-.015,width,.186,depth,'dark')
        block(0,canopy-.012,depth-.008,width+.024,.108,.036,accent)
        # Dark recess, double leaves with framed mullions, or a ribbed shutter.
        block(0,1.458,.036,2*half,2.75,.095,'black')
        if industrial:
            flat(0,1.472,.096,2*half-.19,2.656,'vents')
            flat(0,.255,.104,2*half-.2,.147,'warning')
            flat(0,1.20,.113,.282,.098,'black')
        else:
            for s in (-1,1):
                flat(s*.578,1.43,.098,1.08,2.533,'glass')
                flat(s*.578,.252,.112,1.08,.165,'metal')
                flat(s*.578,2.276,.113,1.08,.045,'chrome')
                block(s*.14,1.24,.119,.048,.502,.099,'chrome')
        for s in (-1,1):
            block(s*(half-.048),1.459,.061,.109,2.769,.149,'metal')
    # Recess returns, lintel and night lights are outside the old glazing.
    edge=half+.227
    head=canopy-.094
    block(0,(head+2.79)*.5,.069,2*half+.018,head-2.79,.163,'dark')
    flat(0,(head+2.79)*.5,.164,2*half-.066,(head-2.79)*.61,'vents')
    for s in (-1,1):
        u=s*edge
        block(u,(head+.083)/2,.097,.43,head-.083,.215,finish)
        flat(u,1.99,.215,.213,.60,'black')
        flat(u,2.01,.222,.087,.449,'lamp')
        block(s*(width*.5-.35),canopy-.114,.623,.52,.046,.222,'lamp')
        # Return the stone plinth and paired corner fins to the terrace.
        start=half+.451
        end=w/2-.326-s*shift
        block(s*(start+end)*.5,.247,.041,end-start,.286,.113,'stone')
        block(s*(w*.5-.163)-shift,(cap+.09)*.5,.063,.285,cap-.09,.15,finish)
        flat(s*(w*.5-.163)-shift,(cap+.09)*.5,.152,.077,cap-.314,accent)
    # Bracket-mounted building number and access panel.
    u=edge+.613
    block(u,1.877,.06,.706,.712,.136,'black')
    flat(u,2.13,.14,.633,.094,accent)
    address(flat,u,1.81,.143,number)
    flat(-edge,1.195,.218,.243,.341,'black')
    flat(-edge,1.287,.229,.141,.066,'green')
    for j in range(3):
        flat(-edge,1.194-.048*j,.23,.127,.019,'chrome')
    # Accentuate the storey break above the shop, all the way around the plinth.
    # The setback is kept clear for future maintenance access to upper floors.
    m.box((x,cap-.138,z),(w+.284,.172,d+.394),'metal')
    m.box((x,cap-.232,z),(w+.226,.062,d+.341),accent)
    # On the existing glazed street entrances, add a differentiated solid sill,
    # projecting bay and one bank of louvers on each side.
    if old:
        for s in (-1,1):
            u=s*(w/2-1.262)
            block(u,1.628,.065,1.459,2.38,.143,'dark')
            flat(u,1.672,.15,1.277,2.096,'vents')
            block(u,2.881,.104,1.654,.151,.226,finish)
            block(u,.474,.108,1.619,.124,.247,finish)
    # Shallow balustrade with solid piers at the two returns.
    for y,a,k in [(cap+.166,.40,'dark'),(cap+.404,.081,'chrome')]:
        block(-shift,y,-.176,w-.214,a,.154,k)
    for s in (-1,1):
        block(s*(w/2-.41)-shift,cap+.201,-.179,.227,.482,.249,finish)


def build(m,scene):
    buildings=identify(scene)
    for name,e in buildings.items():
        x,_,z=xyz(e)
        zone=('Rail' if x>100 else 'North' if z>95 and x>0 else
              'Park' if z>50 else 'West' if x<0 else 'Civic' if x<44 else 'Exchange')
        m.group('DQ53'+zone,ZONES[zone])
        street(m,name,e)
    assert sum(len(v)-2 for k,fs in m.faces.items() if k.startswith('DQ53')
               for v,_,_ in fs)<=9500
