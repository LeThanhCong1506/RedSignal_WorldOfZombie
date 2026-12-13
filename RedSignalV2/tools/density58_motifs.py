"""Single-material curbside remnants. The local +X axis points into the street."""
import math
from outbreak_props import Frame
from outbreak_shopfronts import floor_sheet, sheet

LABELS = [
    'Vali khóa đai và vé xe',
    'Hộp sơ cứu bỏ quên',
    'Radio đứt dây',
    'Kiện hàng bung nắp',
    'Túi vải có quai xách',
    'Sọt hàng văng ra đường',
    'Bảng sơ tán gập dở',
    'Vali tay kéo và hồ sơ',
    'Thùng thuốc từ trạm y tế',
    'Màn hình vỡ và dây điện',
    'Bưu kiện chờ giao',
    'Chăn bông rơi khỏi túi',
    'Sọt nhu yếu phẩm lật úp',
    'Bảng tin kẹt bên lề',
    'Chăn cuộn cạnh túi đồ',
    'Khay vật tư cứu hộ',
    'Thanh chắn gãy một chân',
    'Cọc tiêu đỏ nằm ngang',
    'Đèn cảnh báo hết điện',
    'Trụ phản quang gãy',
    'Rào chắn nghiêng',
    'Cọc tiêu và băng rào',
    'Biển chuyển hướng rơi',
    'Rào hỏng thanh giằng',
    'Cọc tiêu bạc màu',
    'Đèn công trường bị bỏ lại',
    'Cột phân làn bị đổ',
    'Rào nghiêng cạnh đế cao su',
    'Biển cấm đường gãy cán',
]


def _street(f,x,y,z,w,h,key,slope=0):
    sheet(Frame(f.m,f.p(x,y,z),f.yaw+90),0,0,0,w,h,key,slope)


def _top(f,x,y,z,w,d,key,turn=0):
    floor_sheet(f,x,y,z,turn,key,w,d)


def _seat(f,start):
    """Move only these inclined parts down to the host surface."""
    faces=f.m.faces[f.m.k][start:]
    floor=f.o[1]-f.m.p[1]
    dy=floor-min(v[:,1].min() for v,k,n in faces)
    for v,_,_ in faces:
        v[:,1]+=dy


def _stem(f,x,y,z,r,h,key,n=7):
    # Vertical shells are always seated. No hidden bottom or duplicate caps.
    base=[f.p(x+r*math.cos(math.tau*j/n),y,z+r*math.sin(math.tau*j/n)) for j in range(n)]
    rim=[p+[0,h,0] for p in base]
    for j,p in enumerate(base):
        f.m.quad([p,base[j-1],rim[j-1],rim[j]],key,p-f.p(x,y,z))
    for j in range(1,n-1):
        f.m.quad([rim[0],rim[j],rim[j+1]],'metal',(0,1,0))


def _satchel(f,z,w,d,h,tint):
    # Clipped corners and a tapered rim avoid a perfect cuboid silhouette.
    points=[(-.5,-.38),(-.39,-.5),(.39,-.5),(.5,-.38),
            (.5,.38),(.39,.5),(-.39,.5),(-.5,.38)]
    def loop(y,a):
        return [f.p(x*w*a,y,z+t*d*a) for x,t in points]
    previous=loop(0,.86)
    for y,a,key in ((h*.24,1,tint),(h*.72,1,tint),(h*.79,1,'char'),(h,.848,tint)):
        rim=loop(y,a)
        for j,p in enumerate(previous):
            f.m.quad([p,previous[j-1],rim[j-1],rim[j]],key,p-f.p(0,p[1]-f.o[1],z))
        previous=rim
    for j in range(1,7):
        f.m.quad([rim[0],rim[j],rim[j+1]],tint,(0,1,0))


def _bag(f,i,rng):
    case=i in (0,7)
    color={0:'dirtyBlue',4:'dirtyGreen',7:'dirtyRed',11:'trim',14:'board'}[i]
    h=.278 if case else .335
    z=-.27
    _satchel(f,z,.565,.831,h,color)
    for side in (-1,1):
        p=z+side*.217
        for x in (-1,1):
            _street(Frame(f.m,f.o,f.yaw+(180 if x<0 else 0)),.284,h*.47,p*x,.052,h*.52,'char')
            f.m.quad([f.p(x*a,y,p+t) for a,y,t in
                      [(.284,.7*h,-.026),(.284,.7*h,.026),(.237,h+.002,.026),(.237,h+.002,-.026)]],
                     'char',(0,1,0))
        _top(f,0,h+.002,p,.475,.052,'char')
        _top(f,.13,h+.004,p,.063,.057,'chrome')
    if case:
        end=.507 if i==7 else .247
        for x in (-.095,.095):
            f.box((x,.099,(end+.131)*.5),(.023,.023,end-.131),'chrome')
        f.box((0,.1,end),(.267,.042,.055),'rubber')
        _top(f,.014,h+.005,z,.182,.129,'ticket',-14)
        _top(f,.103,.003,.775,.28,.346,'letter' if i==7 else 'ticket',rng.uniform(-27,27))
    else:
        for x in (-.067,.067):
            f.beam((x,h+.009,z-.18),(x,h+.082,z),.026,.027,'rubber',(1,0,0))
            f.beam((x,h+.082,z),(x,h+.009,z+.18),.026,.027,'rubber',(1,0,0))
        # A collapsed bundle with a turned-back cuff and loose hem.
        last=None
        for j,t in enumerate((.281,.379,.592,.73,.862)):
            top=(.009,.104,.154,.099,.008)[j]
            row=[f.p(x+(j%2)*.032,y,t+dz) for x,y,dz in
                 ((-.269,.0,-.03),(-.069,top,.074),(.071,top*.8,-.027),(.285,0,.061))]
            if last:
                for k in range(3):
                    f.m.quad([last[k],last[k+1],row[k+1],row[k]],
                             'dirtyWhite' if j==3 else ('blue' if i==11 else 'dust'),(0,1,0))
            last=row


def _med(f,i,rng):
    tint={1:'dirtyWhite',8:'dirtyGreen',15:'dirtyBlue'}[i]
    h=.367 if i!=15 else .159
    f.box((0,h/2,-.247),(.474,h,.724),tint)
    f.box((0,h-.013,-.247),(.488,.043,.741),'trim')
    if i==15:
        _top(f,0,h+.011,-.247,.445,.704,'black')
        for j,k in enumerate(('ivory','dust','dirtyWhite')):
            f.box((.01*j,h+.046,-.469+j*.205),(.36,.073,.181),k)
        _top(f,0,h+.084,-.243,.289,.174,'letter',2)
    else:
        _top(f,0,h+.011,-.247,.439,.696,tint)
        for k,(w,d) in enumerate(((.269,.089),(.089,.269))):
            _top(f,0,h+.013+.001*k,-.247,w,d,'red')
            _street(f,.24+.001*k,h*.48,-.247,w*.75,d*.75,'red')
        for t in (-.51,.016):
            f.box((.244,h-.059,t),(.02,.094,.051),'metal')
        _top(f,-.03,h+.014,-.493,.24,.115,'letter')
    for j in range(3):
        x,y,z=(-.132+j*.136,.113+.044*(j%2),.451+.113*j+rng.uniform(-.028,.028))
        _stem(f,x,0,z,.053,y,'dirtyWhite' if j!=1 else 'amber',6)
        _stem(f,x,y,z,.038,.031,'red' if j%2 else 'blue',5)
    # Keep the loose page clear of the raised shoulder line.
    x,y=(.04,.005) if i in (1,8) else (-.147,.004)
    _top(f,x,y,.919,.221,.274,'letter',11)


def _device(f,i,rng):
    tv=i==9
    h=.147 if tv else .298
    z=-.207
    f.box((0,h/2,z),(.536,h,.711),'char' if tv else 'dirtyGold')
    f.box((0,h,z),(.569,.042,.741),'trim' if tv else 'dirtyMetal')
    _top(f,0,h+.023,z,.511,.692,'broken' if tv else 'vents')
    _street(f,.27,h*.49,z,.56,h*.63,'vents' if tv else 'grid')
    if tv:
        _top(f,.229,h+.025,z+.215,.024,.039,'dirtyRed')
        f.box((0,.069,-.638),(.347,.041,.167),'char')
    else:
        f.box((.067,h+.054,-.424),(.239,.072,.143),'dark')
        _top(f,.067,h+.091,-.424,.201,.106,'glasslit')
        for j in range(3):
            _stem(f,-.145,h+.022,-.438+.139*j,.043,.062,'char',6)
    pts=[(.17,.069,.141),(.189,.015,.293),(.024,.015,.46),(-.067,.015,.43),
         (-.112,.015,.616),(-.021,.015,.831),(.133,.015,rng.uniform(.72,.92))]
    for a,b in zip(pts,pts[1:]):
        f.beam(a,b,.018,.018,'rubber',(0,1,0))
    f.box(pts[-1],(.097,.03,.054),'black')


def _parcel(f,i,rng):
    if i==10:
        for j,z in enumerate((-.55,.099,.684)):
            g=Frame(f.m,f.p(.059*(j-1),0,z),f.yaw+rng.uniform(-9,9))
            h=.223+.117*(j%2)
            g.box((0,h/2,0),(.451,h,.486),'board' if j!=2 else 'wood')
            _top(g,0,h+.003,0,.077,.486,'dust')
            _street(g,.228,h/2,0,.239,.157,'ticket' if j==0 else 'letter')
            _top(g,-.116,h+.005,.064,.129,.166,'letter')
        return
    if i==12:
        # A toppled crate lies mouth-down. One bottle remains half covered.
        f.box((0,.288,-.217),(.511,.039,.771),'dirtyBlue')
        _top(f,0,.31,-.217,.477,.738,'grid')
        for sign in (-1,1):
            f.box((.238*sign,.135,-.217),(.036,.27,.764),'dirtyBlue')
            f.box((0,.136,-.217+.366*sign),(.443,.272,.033),'trim')
        _street(f,.258,.138,-.217,.711,.169,'vents')
        _top(f,.016,.313,-.103,.192,.25,'ticket',-18)
        for j,hue in enumerate(('dirtyGreen','amber')):
            g=Frame(f.m,f.p(-.099+.238*j,.065*math.sqrt(.75),.39+.312*j),f.yaw-32+45*j)
            # Flat-bottomed, capped, hexagonal bottles.
            g.tube((0,0,-.136),(0,0,.135),.065,hue,6)
            g.box((0,0,.156),(.064,.064,.062),'dirtyWhite')
        return
    key='wood' if i==5 else 'board'
    f.box((0,.024,-.245),(.49,.048,.687),key)
    for s in (-1,1):
        f.box((0,.175,-.245+.33*s),(.49,.29,.026),key)
        if i==5:
            for y in (.103,.257):
                f.box((.232*s,y,-.245),(.026,.096,.635),'wood')
        else:
            f.box((.231*s,.175,-.245),(.028,.299,.635),key)
            f.beam((.232*s,.32,-.245),(.312*s,.438,-.245),.021,.634,'board')
    for j in range(3):
        f.box((0,.157+.02*j,-.445+.201*j),(.401,.218+.04*j,.187),('dust','dark','dirtyBlue')[j])
    _top(f,0,.35,-.044,.318,.152,'letter')
    for j in range(3):
        x=-.142+.136*j
        _stem(f,x,0,.367+.195*j,.076,.206 if j!=2 else .124,
              'amber' if i==5 else ('dirtyRed' if j==1 else 'green'))


def _sign(f,i,rng):
    if i==28:
        g=Frame(f.m,f.p(0,0,-.205),f.yaw+rng.uniform(-9,9))
        g.box((0,.031,0),(.557,.062,.813),'dirtyMetal')
        _top(g,0,.033+.031,0,.493,.763,'red')
        _top(g,0,.066,0,.139,.603,'ivory')
        g.box((0,.026,.759),(.088,.052,.725),'rust')
        for z in (-.369,.369):_top(g,0,.068,z,.052,.048,'black')
        return
    contact=len(f.m.faces[f.m.k])
    height=.655 if i==6 else .458
    p=.265
    for sign in (-1,1):
        for z in (-.355,.355):
            f.beam((sign*p,.014,z),(0,height,z),.037,.053,'metal')
    a=.097
    for side in (-1,1):
        for d,w,key in ((.022,.686,'char'),(.025,.608,'notice' if i==6 else 'news')):
            x1=p*(1-a/height)+d
            x2=d
            corners=[f.p(side*x,y,z) for x,y,z in
                     [(x1,a,-w/2),(x1,a,w/2),(x2,height,w/2),(x2,height,-w/2)]]
            f.m.quad(corners,key,f.r[:,0]*side)
    f.box((0,height,.0),(.077,.058,.86),'dirtyRed')
    _seat(f,contact)
    x,y=(.092,.005) if i in (6,13) else (-.086,.004)
    _top(f,x,y,.744,.351,.429,'notice' if i==13 else 'news',rng.uniform(-15,15))


def _traffic(f,i,rng):
    if i in (16,20,23,27):
        high={16:.276,20:.488,23:.19,27:.388}[i]
        low=.068 if i in (16,23) else .221
        for s,y in ((-1,low),(1,high)):
            f.box((0,.035,s*.688),(.551,.07,.166),'rubber')
            f.beam((0,.052,s*.69),(-.025,y+.087,s*.69),.077,.063,'rust',(1,0,0))
        f.beam((.028,low,-.859),(.028,high,.859),.133,.043,'dirtyWhite',(1,0,0))
        for n in range(8):
            z=-.735+n*.201
            yy=low+(z+.859)*(high-low)/1.718
            _street(f,.052,yy,z,.099,.114,'red' if i!=27 else 'char',(high-low)/-1.718)
        # Loose brace attached to one foot. Keep it away from the opposite pad.
        f.beam((-.219,.08,-.692),(-.116,.019,.513),.042,.035,'metal',(0,1,0))
        if i in (23,27):
            f.box((-.09,.048,.973),(.347,.096,.158),'rubber')
        return
    if i in (17,21,24):
        # Turn the tapered cone on its side and seat its base on a single edge.
        from outbreak_props import cone
        contact=len(f.m.faces[f.m.k])
        direction=1 if i!=24 else -1
        g=Frame(f.m,f.p(.012,.007,-.353*direction),f.yaw-90*direction+rng.uniform(-9,9))
        cone(g,True)
        _seat(f,contact)
        if i==24:
            for j,(v,key,ns) in enumerate(f.m.faces[f.m.k][contact:],contact):
                if key=='red':f.m.faces[f.m.k][j]=(v,'dirtyGold',ns)
        if i==21:
            _top(f,.213,.005,.55,.05,.863,'warning',9)
        else:
            _top(f,.049,.005,.713*direction,.253,.361,'news' if i==17 else 'letter',17)
        return
    if i in (18,25):
        f.box((0,.109,-.202),(.408,.218,.396),'dirtyGold')
        f.box((0,.041,-.202),(.456,.082,.45),'rubber')
        _street(f,.207,.135,-.202,.336,.078,'warning')
        _stem(f,0,.218,-.202,.142,.041,'metal')
        _stem(f,0,.259,-.202,.113,.202,'amber' if i==18 else 'red',9)
        _stem(f,0,.461,-.202,.126,.028,'char')
        f.box((.039,.063,.521),(.217,.126,.446),'dirtyMetal')
        _top(f,.039,.129,.521,.172,.344,'warning')
        return
    if i==22:
        f.beam((-.134,.031,-.914),(.119,.031,.838),.072,.062,'rust',(0,1,0))
        g=Frame(f.m,f.p(0,0,.142),f.yaw+rng.uniform(-8,8))
        g.box((0,.093,0),(.586,.062,.757),'dark')
        _top(g,0,.127,0,.556,.721,'dirtyGold')
        _top(g,0,.129,0,.071,.442,'black')
        for s in (-1,1):
            g.m.quad([g.p(0,.131,.321),g.p(0,.131,.047),g.p(.183*s,.131,.047)],'black',(0,1,0))
        return
    f.box((.041,.036,-.661),(.464,.072,.453),'char')
    _stem(f,.041,.072,-.661,.129,.079,'dirtyMetal')
    g=Frame(f.m,f.p(-.042,0,-.284),f.yaw+rng.uniform(-7,9))
    ends=[0,.362,.429,.537,.611,1.21]
    for j,(a,b) in enumerate(zip(ends,ends[1:])):
        g.box((0,.051,(a+b)/2),(.113,.102,b-a),('rust','dirtyWhite','red','dirtyWhite','dirtyMetal')[j])
    _top(g,0,.105,.967,.096,.29,'warning')
    if i==26:
        f.box((.25,.061,-.09),(.151,.122,.408),'dirtyGold')
        _top(f,.25,.125,-.09,.124,.341,'warning')


def draw(f,index,rng):
    """Add one low detail group to the caller's current local mesh."""
    if not 0<=index<len(LABELS):
        raise ValueError(index)
    t=Frame(f.m,f.p(rng.uniform(-.017,.017),0,rng.uniform(-.033,.033)),f.yaw+rng.uniform(-2.1,2.1))
    fn=(_bag if index in (0,4,7,11,14) else _med if index in (1,8,15)
        else _device if index in (2,9) else _parcel if index in (3,5,10,12)
        else _sign if index in (6,13,28) else _traffic)
    fn(t,index,rng)
