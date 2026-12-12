"""Meter-scale street vehicles. All geometry is batched into the caller's group."""
import math
import numpy as np
from geometry import orient
from finishes import PALETTE


def car(m, kind, x, y, z, yaw, color, variant=0):
    """Place a car at the tire contact plane. A positive local Z points forward.

    0 parked, 1 cracked screen, 2 raised hood, 3 crumpled quarter panel.
    Includes two inset collision volumes. No new materials, atlas entries or entities.
    """
    if kind not in ('sedan', 'van', 'taxi') or color not in PALETTE:
        raise ValueError((kind, color))
    van, taxi = kind == 'van', kind == 'taxi'
    state = variant % 4
    rot = orient(yaw)
    pos = np.array([x, y, z], dtype=float)
    w, tire, half_axle, nose = (.92, .348, 1.438, 2.335) if van else (.883, .323, 1.364, 2.248)
    belt, deck = (1.011, 1.087) if van else (.821, .907)
    cabin_w = w - .06
    cabin_back, cabin_front = (-nose+.128, 1.748) if van else (-1.685, 1.217)
    roof_w, roof_h = (.785, 2.185) if van else (.694, 1.436)
    roof_back, roof_front = (-2.169, 1.266) if van else (-.976, .579)
    open_hood = state == 2
    Y, Z = (0, 1, 0), (0, 0, 1)

    def world(p):
        return pos + rot @ p

    def face(key, pts, normal):
        m.quad(np.asarray(pts) @ rot.T + pos, key, rot @ normal)

    def box(key, p, size):
        m.box(world(p), size, key, yaw)

    def panel(key, s, h0, h1, z0, z1, off=.006):
        xx = s*(w+off)
        face(key, [(xx,h0,z0), (xx,h0,z1), (xx,h1,z1), (xx,h1,z0)], (s,0,0))

    def plate(key, s, x0, x1, h0, h1, off=.007):
        zz = s*(nose+off)
        face(key, [(x0,h0,zz), (x1,h0,zz), (x1,h1,zz), (x0,h1,zz)], (0,0,s))

    def upper(v, s, zz, off=.0):
        return (s*(cabin_w+(roof_w-cabin_w)*v+off), deck+(roof_h-deck)*v, zz)

    # Inset chassis fills the interior of the wheel wells.
    box('rubber', (0,.427,0), (1.445,.452,nose*2-.35))
    m.collision(world((0, (.16+deck)/2, 0)), (2*w-.045, deck-.16, 2*nose-.036), yaw)
    m.collision(world((0, (deck+roof_h)/2, (roof_front+roof_back)/2)),
                (2*roof_w, roof_h-deck, roof_front-roof_back+.34), yaw)

    # Twelve-sided tread with a recessed outer face and contrasting hub spokes.
    for s in (-1, 1):
        normal = (s,0,0)
        for center in (-half_axle, half_axle):
            def rim(r, xx, j):
                a = math.pi*j/6
                return (s*xx, tire + r*math.sin(a), center + r*math.cos(a))
            for j in range(12):
                def arc(r, xx):
                    return [rim(r,xx,j),rim(r,xx,j+1)]
                face('rubber', arc(tire, w-.165)+arc(tire, w+.01)[::-1],
                     (0,math.sin((j+.5)*math.pi/6),math.cos((j+.5)*math.pi/6)))
                face('black', arc(tire,w+.01)+arc(tire*.633,w+.027)[::-1],normal)
                face('chrome' if j%2 else 'metal',arc(tire*.633,w+.027)+[rim(0,w+.04,j)],normal)
                if j%2:
                    face('dark',[rim(tire*.49,w+.039,j),rim(tire*.49,w+.039,j+1),
                                 rim(tire*.155,w+.045,j+.5)],normal)
            # Flared painted arch follows the tire instead of hiding its upper half.
            panel('black',s,.229,tire*2+.085,center-tire-.074,center+tire+.074,-.091)
            for j in range(6):
                u, v = rim(tire+.034,w+.032,j), rim(tire+.034,w+.032,j+1)
                a, b = rim(tire+.073,w,j), rim(tire+.073,w,j+1)
                face('trim' if van else color, [u,v,b,a], normal)
                face(color,[a,b,(s*w,belt,b[2]),(s*w,belt,a[2])],normal)
                face('black',[u,v,(s*(w-.091),v[1],v[2]),(s*(w-.091),u[1],u[2])],
                     (0,-math.sin((j+.5)*math.pi/6),-math.cos((j+.5)*math.pi/6)))

        # Tapered ends, door skins and side trim.
        r = tire+.073
        for z0,z1 in ((-nose+.129,-half_axle-r),(-half_axle+r,half_axle-r),
                      (half_axle+r,nose-.129)):
            panel(color,s,.233,belt,z0,z1,0)
            panel('rubber',s,.231,.304,z0,z1)
            panel('trim',s,.427,.485,z0,z1)
            face('rubber',[(s*w,.233,z0),(s*w,.233,z1),
                           (s*.688,.233,z1),(s*.688,.233,z0)],(0,-1,0))
        for side in (-1,1):
            zz = side*nose
            face(color, [(s*w,.233,zz-side*.129),(s*(w-.111),.233,zz),
                         (s*(w-.111),belt,zz),(s*w,belt,zz-side*.129)],(s,0,side))
            face(color,[(s*w,belt,zz-side*.129),(s*(w-.111),belt,zz),
                        (s*cabin_w,deck,zz-side*.128)],(s,1,side))
            face('rubber',[(s*w,.233,zz-side*.129),(s*(w-.111),.233,zz),
                           (s*.687,.233,zz),(s*.687,.233,zz-side*.129)],(0,-1,0))
        face(color,[(s*w,belt,-nose+.129),(s*w,belt,nose-.129),
                    (s*cabin_w,deck,nose-.128),(s*cabin_w,deck,-nose+.128)],normal)
        for threshold in (-.87,.288 if van else -.122,.856):
            panel('trim',s,.306,belt,threshold,threshold+.017)
        for handle in (-.693, .442 if van else .053):
            panel('dark',s,belt-.129,belt-.068,handle-.028,handle+.204)
            panel('chrome',s,belt-.097,belt-.062,handle,handle+.176,.012)
        panel('amber',s,belt-.15,belt-.095,nose-.352,nose-.216)
        if taxi:
            panel('black',s,.543,.638,-.897,.897)
            for i in range(9):
                start=-.873+i*.193
                panel('ivory',s,.544,.638,start,start+.097,.013)
        if s==-1 and state==3:
            for i in range(4):
                face('metal' if i%2 else 'dark',[(s*(w+.018),.49+i*.038,-.86),
                     (s*(w+.018),.511+i*.038,-.88),(s*(w+.018),.661+i*.022,-.262+i*.104)],normal)
        # Sloping cabin sides, rubber seals, window pillars and a painted C-pillar.
        face(color,[upper(0,s,cabin_back),upper(0,s,cabin_front),
                    upper(1,s,roof_front),upper(1,s,roof_back)],normal)
        panes=([(-2.119,-1.992,-1.32,-1.32),(-1.228,-1.228,.154,.154),(.267,.267,1.587,1.199)]
               if van else [(-1.486,-.905,-.194,-.217),(-.085,-.122,1.06,.543)])
        for i,(a,b,c,d) in enumerate(panes):
            lo=.21 if van and i<2 else .079
            for edge,key,offset in ((0,'black',.006),(.028,'glass',.012)):
                if van and i<2:key='dark' if not edge else color
                if state==3 and s==-1 and i==0:key='black'
                face(key,[upper(lo+edge,s,a+edge,offset),upper(lo+edge,s,c-edge,offset),
                          upper(.929-edge,s,d-edge,offset),upper(.929-edge,s,b+edge,offset)],normal)
            if van and i<2:
                for h in (.333,.411,.489):
                    face('metal',[upper(h,s,b+.06,.018),upper(h,s,d-.06,.018),
                                  upper(h+.024,s,d-.06,.018),upper(h+.024,s,b+.06,.018)],normal)
        for h in (.014,.044):
            face('trim' if h<.02 else 'chrome',[upper(h,s,cabin_back+.091,.009),
                 upper(h,s,cabin_front-.082,.009),upper(h+.024,s,cabin_front-.105,.009),
                 upper(h+.024,s,cabin_back+.114,.009)],normal)
        # Mirror housings on the forward side windows.
        mz = cabin_front - .236
        box('black',(s*.916,deck+.102,mz),(.215,.11,.122))
        face('chrome',[(s*.864,deck+.067,mz-.064),(s*1.006,deck+.067,mz-.064),
                      (s*1.006,deck+.145,mz-.064),(s*.864,deck+.145,mz-.064)],(0,0,-1))

    # One shallow roof crown, gutters and windshield surrounds.
    box(color,(0,roof_h+.018,(roof_front+roof_back)/2),(2*roof_w,.039,roof_front-roof_back))
    for s in (-1,1):
        box('trim',(s*(roof_w-.05),roof_h+.044,(roof_front+roof_back)/2),
            (.03,.022,roof_front-roof_back-.05))
    if taxi:
        box('black',(0,roof_h+.085,-.196),(.577,.069,.218))
        box('yellow',(0,roof_h+.18,-.196),(.493,.146,.193))
        for s in (-1,1):
            for i in range(4):
                xx=-.163+.09*i
                face('black',[(xx,roof_h+.156,-.196+s*.102),(xx+.054,roof_h+.156,-.196+s*.102),
                     (xx+.054,roof_h+.222,-.196+s*.102),(xx,roof_h+.222,-.196+s*.102)],(0,0,s))
    if van:
        for xx in (-.546,-.273,0,.273,.546):
            box('metal',(xx,roof_h+.04,-.55),(.042,.027,2.675))
    for s,lower,upper_z in ((1,cabin_front,roof_front),(-1,cabin_back,roof_back)):
        def screen(a,t,offset):
            return (a*(cabin_w+(roof_w-cabin_w)*t),deck+(roof_h-deck)*t,
                    lower+(upper_z-lower)*t+s*offset)
        def window(key,lo,hi,margin,offset):
            face(key,[screen(-margin,lo,offset),screen(margin,lo,offset),
                      screen(margin,hi,offset),screen(-margin,hi,offset)],(0,0,s))
        window(color,0,1,1,0)
        window('black',.109 if van and s==-1 else .044,.96,.949,.009)
        window('glass',.134 if van and s==-1 else .093,.912,.911,.018)
        if s==1:
            for a in (-.791,.014):
                face('black',[screen(a,.128,.031),screen(a+.69,.205,.031),
                              screen(a+.69,.236,.031),screen(a,.156,.031)],Z)
            if state in (1,3):
                cx,cy=(-.368,.54) if state==1 else (.447,.455)
                for u,v in ((-.375,-.134),(-.17,.304),(.217,.177),(.379,-.14),(.021,-.23)):
                    face('chrome',[screen(cx,cy,.042),screen(cx+.016,cy+.018,.042),
                                   screen(cx+u,cy+v,.042)],Z)
        if van and s==-1:
            face('trim',[screen(-.036,0,.027),screen(.036,0,.027),
                         screen(.036,1,.027),screen(-.036,1,.027)],(0,0,-1))

    # Hood, trunk lid and end caps.
    for s,z0 in ((-1,cabin_back),(1,cabin_front)):
        ze=s*(nose-.128)
        if s==1 and open_hood:
            box('black',(0,belt-.037,(ze+z0)/2),(1.541,.073,ze-z0))
            box('vents',(0,belt+.012,(ze+z0)/2),(.533,.094,(ze-z0)*.751))
            box('metal',(-.504,belt+.003,(ze+z0)/2),(.208,.067,(ze-z0)*.542))
            # Raised lid is double-sided. The perimeter leaves the fenders intact.
            for q in (-1,1):
                face(color,[(q*cabin_w,deck,ze),(q*.742,deck,ze),(q*.742,deck,z0),
                            (q*cabin_w,deck,z0)],Y)
            zh=z0+.612*(ze-z0)
            yh=deck+.79*(ze-z0)
            verts=[(-.742,deck,z0),(.742,deck,z0),(.742,yh,zh),(-.742,yh,zh)]
            face(color,verts,Y)
            face('trim',[(xx,yy-.018,zz) for xx,yy,zz in verts],(0,-1,0))
            for q in (-1,1):
                m.tube(world((q*.67,belt,ze-.05)),world((q*.67,yh-.012,zh)),.013,'metal',4)
        elif abs(ze-z0)>1e-5:
            face(color,[(-cabin_w,deck,z0),(cabin_w,deck,z0),
                        (cabin_w,deck,ze),(-cabin_w,deck,ze)],Y)
        face('rubber',[(-.688,.233,s*nose),(.688,.233,s*nose),
                       (.688,.233,s*(nose-.188)),(-.688,.233,s*(nose-.188))],(0,-1,0))
        face(color,[(-w+.111,belt,s*nose),(w-.111,belt,s*nose),(cabin_w,deck,ze),(-cabin_w,deck,ze)],(0,1,s))
        plate(color,s,-w+.111,w-.111,.233,belt,0)
        box('trim',(0,.357,s*(nose+.017)),(2*w-.102,.174,.127))
        plate('black',s,-.73,.73,.298,.367,.085)
        plate('ivory',s,-.213,.213,.387,.511,.092)
        plate('dark',s,-.159,.154,.423,.468,.097)
        for q in (-1,1):
            center=q*.592
            top=belt-.025
            plate('black',s,center-.185,center+.185,top-.173,top)
            key=('dark' if state==1 and q==1 else 'lamp') if s==1 else 'red'
            plate(key,s,center-.155,center+.155,top-.151,top-.023,.014)
            plate('amber',s,center+.119*q-.028,center+.119*q+.028,top-.151,top-.023,.022)
            plate('red' if s==-1 else 'chrome',s,center-.074,center+.074,.339,.391,.094)
    plate('vents',1,-.387,.387,.541,belt-.056)
    plate('chrome',1,-.37,.37,belt-.099,belt-.064,.016)
    plate('black',1,-.053,.053,belt-.173,belt-.075,.023)
    if van:
        plate('trim',-1,-.019,.019,.455,belt)
        plate('black',-1,-.216,-.056,.642,.706,.018)
    else:
        plate('chrome',-1,-.38,.38,.692,.717)
