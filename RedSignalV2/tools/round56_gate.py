"""V27 service entrance, measured from the RS55 Studio snapshot.

Keep the existing road and station support boxes. The folded steel threshold
bridges their 62.5 mm step visually. The only new boxes are outside the
carriageway and the two 1.06 m footways.
"""
from geometry import xyz


def build(m, scene):
    by = {e['id']: e for e in scene}

    def slab(key, label):
        e = by[key]
        assert e['name'].startswith(label) and e['visible'] and e['ActiveSelf']
        assert e['collidable'] and len(e['colliders']) == 1
        assert e['colliders'][0]['colliderType'] == 'Box' and 'Box001.' in e['mesh']
        assert xyz(e, 'rotation') in ((0,0,0), (0,180,0))
        x,y,z = xyz(e)
        w,h,d = xyz(e,'scale')
        return tuple(round(q,6) for q in (x-w/2,x+w/2,z-d/2,z+d/2,y+h/2))

    assert slab('jLBWdttl','RS Road V27') == (163,181,11,17,.062)
    assert slab('c7jXr0vo','Station forecourt') == (146.1,167.9,-1.5,29.5,.1245)
    assert slab('qUq5fk9w','RS Pavement V27 L') == (167.96,173.6,9.94,11,.143)
    assert slab('YdCHijV9','RS Pavement V27 R') == (167.96,173.6,17,18.06,.143)
    m.group('Gate56East',(167,0,14))
    b=m.box
    apron=.1245
    toe=168.68
    def height(x):
        t=min(1,max(0,(x-167.90)/(toe-167.90)))
        return apron+(.062-apron)*t

    def surface(corners,key,raise_by=0):
        m.quad([(x,height(x)+raise_by,z) for x,z in corners],key,(0,1,0))

    def rect(a,b,c,d,key,raise_by=0):
        surface([(a,c),(a,d),(b,d),(b,c)], key, raise_by)

    # Keep lanes open. Raised gutter lip is flush with both sidewalk returns.
    # Close the 60 mm strip of ground showing between old paving and forecourt.
    for z in (10.47,17.53):
        b((167.93,.066,z),(.060,.154,1.06),'concrete')
        inner=10.94 if z<14 else 17.06
        b((168.304,.147,inner),(.792,.008,.114),'stone')
        for k in range(4):
            x=168.007+.199*k
            b((x,.154,inner),(.182,.006,.091),'dirtyGold' if k%2==0 else 'char')
    # Approach plate, transverse drain and interrupted nosing at the high end.
    rect(167.90,toe,11,17,'slip')
    rect(167.918,167.964,11.01,16.99,'dirtyMetal',.003)
    rect(168.022,168.266,11.06,16.94,'char',.0035)
    for x in (168.024,168.247):
        rect(x,x+.017,11.069,16.931,'dirtyMetal',.006)
    for j in range(8):
        z=11.07+.7325*j
        rect(168.041,168.247,z,z+.023,'dirtyMetal',.006)
        for n in range(8):
            q=z+.057+.085*n
            rect(168.041,168.247,q,q+.032,'metal',.006)
        x=168.452
        rect(x-.067,x+.067,z+.24,z+.43,'rub',.003)
        rect(x-.05,x+.05,z+.267,z+.404,'dirtyMetal',.006)
    # A continuous hazard border signals the change to the raised service area.
    for z in (11.04,14.27):
        rect(167.46,167.862,z,z+2.69,'char',.005)
        for j in range(7):
            start=z+.032+.349*j
            surface([(167.48,start),(167.48,start+.167),
                     (167.842,start+.407),(167.842,start+.24)],'yellow',.009)
    # The original V27 white edges and first dash lie below the forecourt.
    # Reprint only on the higher plane. The two ramp tips join the existing
    # white lines at the exact x where the slope meets y=.074.
    splice=167.9+(.1245-.074)*.78/.0625
    for z in (11.304,16.696):
        rect(164.24,167.42,z-.053,z+.053,'white',.009)
        rect(167.87,167.90,z-.053,z+.053,'white',.009)
        rect(167.90,168.015,z-.053,z+.053,'white',.009)
        # Taper the overlay to meet the painted road without coplanar faces.
        m.quad([(x,y,z+u) for x,y,u in (
            (168.273,height(168.273)+.009,-.053),(168.273,height(168.273)+.009,.053),
            (splice,.074,.053),(splice,.074,-.053))],'white',(0,1,0))
    rect(164.3423,166.4077,13.93,14.07,'yellow',.009)
    # Right-hand traffic heading west (-X) approaches in the +Z half.
    rect(169.095,169.403,14.26,16.55,'white',.012)
    # A narrow band along the sill catches light on both sides of the drain.
    for z in (11.548,12.832,14.131,15.438):
        rect(168.601,168.624,z,z+1.068,'metal',.002)

    # Keep even the footway continuation clear. Beacon pedestals are on the
    # apron shoulders beyond z=9.94 and z=18.06. Sign faces the eastern road.
    for z in (9.51,18.49):
        x=167.376
        b((x,.1885,z),(.474,.128,.474),'concrete')
        b((x,.767,z),(.312,1.029,.318),'dirtyMetal')
        b((x,1.304,z),(.351,.06,.356),'char')
        for y in (.399,.556,1.077):
            b((x,y,z),(.324,.071,.33),'dirtyGold')
        b((x+.16,.841,z),(.016,.248,.221),'dark')
        for y,key in ((.893,'red'),(.783,'black')):
            m.tube((x+.168,y,z),(x+.184,y,z),.033,key,8)
        if z>14:
            b((x,1.91,z),(.098,1.171,.095),'metal')
            b((x,2.48,z),(.134,.787,2.241),'dark')
            m.sign((x+.077,2.48,z),2.126,.681,'EAST STATION|SERVICE ONLY',90,'black')
            b((x,2.894,z),(.195,.045,2.29),'dirtyMetal')
            b((x+.098,2.815,z),(.057,.029,1.928),'lamp')
            m.collision((x,1.506,z),(.434,2.763,.434))
        else:
            m.tube((x,1.334,z),(x,1.463,z),.111,'amber',10)
            m.tube((x,1.463,z),(x,1.488,z),.123,'dark',10)
            m.collision((x,.806,z),(.434,1.363,.434))
