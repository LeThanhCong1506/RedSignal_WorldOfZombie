"""Fit out the occupied rooms using measured Studio furniture envelopes."""
from studio_v2 import read,vec
from geometry import xyz
from math import radians,cos,sin

forms=[(-48.488,-155.91),(-48.251,-155.91),(-48.47,-155.592),(-48.215,-155.592)]
def changes(scene):
    by={e['id']:e for e in scene}
    bounds=read('lots_furniture')
    def limit(i,axis,side=1):
        return bounds[i]['center'][axis]+side*bounds[i]['extents'][axis]
    a='nBpVpsxH'
    assert xyz(by[a])==(-48.96,.16,-155.78)
    y=.16+limit(a,'y')
    edits={}
    for j,(x,z) in enumerate(forms):
        e=next(e for e in scene if e['name']=='Triage dispatch clipboard '+str(j))
        assert xyz(e,'scale')==(.17,.012,.22)
        angle=radians(xyz(e,'rotation')[1])
        half=.085*cos(angle)+.11*sin(angle)
        assert x-half>-48.645 and x+half<-48.96+limit(a,'x')
        assert z-.14>-155.78+limit(a,'z',-1) and z+.14<-155.78+limit(a,'z')
        edits[e['id']]=dict(position=vec(x,y+.006,z))
    # Align the supply tote with the rear side of the admission counter,
    # between the sill at 26.245 and the wall at 27.57, clear of the switch.
    i='nhmeR027'
    assert 26.91+limit(i,'z',-1)>26.245 and 26.91+limit(i,'z')<27.57
    assert -6.5+limit(i,'x')<-5.425
    edits[i]=dict(position=vec(-6.5,.20-limit(i,'y',-1),26.91))
    desk,monitor='xKWNQO8S','njNpHqHL'
    assert 28.668+limit(desk,'z',-1)>28.2325
    top=.2+limit(desk,'y')
    size=.66
    assert top+size*2*bounds[monitor]['extents']['y']<1.725
    edits[desk]=dict(position=vec(-10,.2,28.668))
    edits[monitor]=dict(position=vec(-10,top-size*limit(monitor,'y',-1),28.599),scale=vec(size,size,size))
    edits['o2E35CQf']=dict(position=vec(-10,.2,29.735))
    assert all(not by[i].get('scripts') and by[i]['ActiveSelf'] for i in edits)
    return edits

def build(m,scene):
    b=m.box
    bounds=read('lots_furniture')
    def top(i,y):
        return y+bounds[i]['center']['y']+bounds[i]['extents']['y']
    m.group('In53Dispatch',(-43,2,-151))
    y=top('nBpVpsxH',.16)
    # Contact pad under the tabletop radio and folded clips on the dispatch forms.
    b((-48.96,(.84+y)/2,-155.78),(.626,.84-y,.409),'rubber')
    for j,(x,z) in enumerate(forms):
        a=radians(5*j)
        b((x-.084*sin(a),y+.015,z-.084*cos(a)),(.105,.006,.022),'metal',j*5)
        for k in range(3):
            u=.048*k-.035
            b((x+u*sin(a),y+.013,z+u*cos(a)),(.114,.002,.009),'trim' if k else 'red',j*5)
    # Eight handles floated in front of the board. Add a carrier and spring clips.
    b((-39.345,2.494,-157.645),(3.564,.15,.063),'metal')
    for j in range(8):
        b((-40.92+.45*j,2.425,-157.596),(.091,.061,.078),'dark')
    for x in (-40.27,-38.141):
        for dx in (-.848,.848):
            b((x+dx,3.03,-157.76),(.055,.111,.145),'metal')
    m.group('In53Office',(-9,1.5,28))
    y=top('xKWNQO8S',.2)
    b((-10,y+.011,28.891),(.588,.022,.199),'rubber')
    for i in range(4):
        b((-10.027,y+.024,28.822+i*.046),(.474,.009,.035),'metal')
        b((-9.763,y+.024,28.822+i*.046),(.042,.009,.035),'red' if i==0 else 'trim')
    for x in (-10.86,-9.43,-8.13):
        b((x,1.228,28.176),(.067,.101,.102),'metal')
    # Leave both sides of the physical shutter and breaker trigger unchanged.
    for x in (-10.95,-6.31):
        b((x,1.4985,25.958),(.482,.011,.292),'trim')
    m.group('In53Tower',(14,2,84))
    # Close the exposed void behind the narrow exit totem and seat it on the floor.
    b((9.596,.247,87.57),(.248,.103,1.41),'trim')
    for z in (87.054,88.086):
        for y in (.46,1.766):
            b((9.132,y,z),(.802,.076,.094),'metal')
    # Small reveal around the back of the visitor monitor and desk mat for the log.
    b((10.45,1.275,83.357),(.295,.016,.203),'trim')
    b((11.61,1.2675,83.43),(.352,.002,.48),'dark')
    m.group('In53Station',(155,2,14))
    # Attach the closed signs to glazing using rear hangers and link the
    # payment readers to the counter, without widening the counter footprint.
    for z in (11.40,14.66):
        for dz in (.583,1.197):
            b((157.544,2.134,z+dz),(.116,.069,.071),'chrome')
            b((157.463,2.39,z+dz),(.027,.149,.029),'metal')
        b((157.58,1.299,z-.95),(.166,.113,.151),'trim')
        b((157.58,1.267,z-.95),(.24,.037,.25),'dark')
    for z in (6.2,10.75,15.3):
        for x in (150.37,153.62):
            b((x,.5845,z),(.535,.012,3.15),'dark')
    for x in (149.827,154.173):
        b((x,2.27,2.787),(.126,1.94,.084),'trim')
