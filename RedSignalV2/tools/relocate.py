"""RedSignal M1 • reroute via the south depot using the Studio world-coordinate snapshot.

The edits are always computed from the unmodified baseline, never accumulated.
This module does not access the editor or write serialized game data.
"""

GARAGE_DZ = -38
MARKET_DZ = -31
COURT_DX = 2.4


def xyz(x, y, z):
    return dict(x=round(x, 6), y=round(y, 6), z=round(z, 6))


def plan(a):
    scene = {e['id']: e for e in a}
    anchors = {
        'CHruqp5T': ('Ambulance station floor', -43, -113),
        'GBkXtCOA': ('Shop terrazzo floor', -21, -63.48),
        'oOjy3D0i': ('South logistics hall walls', -55, -153),
        'r8Vu3w6k': ('Beacon red glass', -18.7, 24.67),
        'f0U272Ru': ('South market tenement base', -22.4, -34),
        'SJ6c0YXw': ('Ambulance chassis', -37, -101.5),
    }
    for key, (name, x, z) in anchors.items():
        e = scene[key]
        p = e['position']
        if e['name'] != name or abs(p['x'] - x) > .01 or abs(p['z'] - z) > .01:
            raise ValueError('Check baseline before moving ' + name)

    edit = {}

    def move(key, dx=0, dy=0, dz=0):
        if key in edit:
            raise ValueError('Two assignments to ' + key)
        e = scene[key]
        p = e['position']
        edit[key] = dict(position=xyz(p['x']+dx, p['y']+dy, p['z']+dz))

    # The groups combine independent objects. Keep the existing road, service
    # pavement M02, side yard tent, pallets and stretcher on their original lots.
    for e in a:
        i, n = e['id'], e['name']
        p = e.get('position', {})
        x, z = p.get('x', 0), p.get('z', 0)
        parent = scene.get(e.get('parentId'), {}).get('name', '')
        if parent.startswith('A Rescue Station ') and -121 <= z <= -105 and -52 <= x <= -34:
            move(i, dz=GARAGE_DZ)
        elif parent == 'QA03 Architecture' and -121 <= z <= -105 and -52 <= x <= -34:
            move(i, dz=GARAGE_DZ)
        elif n.startswith(('UD Rescue Garage A ', 'RS26 Garage ', 'Triage dispatch clipboard')):
            move(i, dz=GARAGE_DZ)
        elif parent.startswith('B Corner Market ') and i != 'eTqAEatv':
            move(i, dz=MARKET_DZ)
        elif -72.5 <= z <= -54 and -27 <= x <= -15 and (
            parent == 'QA03 Architecture' or parent.startswith('Evacuation Street Details ')
            or parent.startswith('Shelter Wayfinding And Receiving ')
            or parent.startswith('Shelter And Market Entrance Recesses ')
            or n.startswith(('UD Minh An Market ', 'Interior Minh An', 'Interior Market '))):
            move(i, dz=MARKET_DZ)
        elif parent.startswith('South Market Infill ') or n.startswith('UD South Market Court '):
            # Clear the view of the beacon from the relocated garage. Keep the
            # next frontage, plaza sidewalk and alley independently fixed.
            move(i, dx=COURT_DX)
        elif parent == 'Ambulance wheels' or (
            parent.startswith('Evacuation Street Details ') and -105 <= z <= -98 and -39 <= x <= -35):
            # Park beside the surviving triage tent rather than across V17.
            move(i, dx=-12.5, dy=-.01, dz=-10)

    # Lights, sound, baked mesh pieces and shop fittings outside the room groups.
    for key in 'v3WY3RQS Ejsf18e5 cW7Q78wN oaxpH6Yp L2ZIqsbk gUSXK2Xi'.split():
        move(key, dz=GARAGE_DZ)
    for key in 'r0j1Tu3k D4nvqasl ygfTkdfp yBpgJTpD fiHJVs9w QK7wdlqH iLBeawXE Xh5ibR48 ZIRPtid6'.split():
        move(key, dz=MARKET_DZ)
    for key in 'DxMrPYsj b7rmGocv ygkN0sHc'.split():
        move(key, dx=COURT_DX)

    # The adjacent depot tower now rests on a narrower podium, still inside
    # the same block and over 1 m west of the station's eaves.
    for key, width in [('oOjy3D0i', 19.6), ('j89OPBdu', 19.94)]:
        move(key, dx=-8.4)
        edit[key]['scale'] = dict(scene[key]['scale'], x=width)
    for key in 'YpeAZoot TB0giVja NsbDqPID'.split():
        move(key, dx=-8.4)

    # Reuse existing physical floors. The vehicle forecourt ends at the
    # backside of the V17 sidewalk, the loading pad against the M09 sidewalk.
    edit['nConrRFw'] = dict(position=xyz(-43, .04, -142.05), scale=xyz(18, .15, 3.86))
    edit['Kgnb1ngg'] = dict(position=xyz(-21.8, .105, -94.98), scale=xyz(13.6, .15, 23.84))
    edit['PiwMG6cd'] = dict(position=xyz(-31.8, .032, -104.42), scale=xyz(6.4, .15, 4.7))
    # Keep the two short fences next to the old garage's treatment area.
    edit['lK14vsbR'] = dict(position=xyz(-54.6, .025, -102.84))
    edit['mzSrpmJM'] = dict(position=xyz(-46.8, .025, -102.84))
    for key in ('kHKiYlu7', 'D2bwOALw', 'tGx8zRXM', 'uQOZfi35'):
        move(key, dx=-.2, dy=-.09, dz=-31.7)
    # The fork sign and stencilled arrows are now in the depot. The old lane
    # dash is directly underneath the new M10 zebra. RSD031 also contains a
    # separate cornice on the tenement, so replace its four boxes independently.
    for key in ('pmFplyCW uEy7Powi cW8uNmmz EGqZ4w5Z Ojzwx1QW mSZRyOp2 '
                'z1vYrp4S Yas4R640 xWcrzif7 mSq9wvYL KZdaQZoG ySDQU6vT '
                'td1HT61w zKizeaqA BiSB5gwy FShrchae w8IkSYot DqYXyQMf').split():
        if scene[key].get('scripts'):
            raise ValueError('Unexpected script on ' + key)
        edit[key] = dict(ActiveSelf=False)
    if sum(scene[k].get('ugcType') == 'SpawnBox' for k in edit) != 3:
        raise ValueError('Check garage spawn points')
    if sum('Unit04_' in scene[k].get('mesh','') for k in edit) != 8:
        raise ValueError('Check ambulance pieces')
    return edit


changes = plan


def build(m, a):
    """Rebuild the shared cornice and provide approach details, in world metres."""
    b = m.box
    m.group('Move01', (-42, 1, -119))
    m.sign((-47.9, 2.62, -157.73), 4.35, 1.63, 'DISPATCH 07|RADIO   04   /   STANDBY', style='navy')
    m.sign((-35, 1.946, -101.49), 3.68, 1.11, '<  MERIDIAN AVE|WESTSIDE MARKET  >', yaw=180, style='green')
    # Staggered white parking bays, a gurney staging line and a service cart.
    for x in (-51.5, -47.5, -43.5):
        b((x, .033, -111.5), (.12, .014, 7.65), 'white')
    b((-47.5, .033, -107.67), (8.12, .014, .12), 'white')
    for k in range(7):
        b((-51.22+.57*k, .034, -116.24), (.108,.014,1.06), 'yellow', yaw=32)
    for x in (-54.9, -46.8):
        b((x, 1.11, -119.6), (.104,2.18,.104), 'metal')
    b((-50.85,2.22,-119.6),(8.25,.14,.17),'trim')
    b((-50.85,1.55,-119.6),(7.96,1.24,.08),'panels')
    m.collision((-50.85,1.13,-119.6),(8.20,2.24,.15))
    m.sign((-50.85,1.65,-119.67),3.94,1.05,'TRIAGE   07|AMBULANCE ONLY',yaw=180,style='red')
    for x in (-54.8, -53.7):
        for z in (-109.78,-109.21):
            b((x,.424,z),(.05,.766,.05),'metal')
            b((x,.092,z),(.096,.126,.12),'rubber')
    for y in (.27,.79):
        b((-54.25,y,-109.49),(1.19,.055,.66),'chrome')
    b((-54.45,.979,-109.49),(.56,.326,.41),'red')
    b((-54.45,1.04,-109.49),(.57,.073,.42),'white')
    b((-54.45,1.165,-109.49),(.25,.053,.09),'dark')
    m.collision((-54.25,.531,-109.49),(1.2,1.0,.66))
    # Two low rows of temporary direction marks leave the actual fork clear.
    for k in range(4):
        b((-42.12,.032,-126+2.3*k),(.115,.012,1.3),'yellow')
        b((-33.48+1.22*k,.113,-104.67),(.82,.012,.095),'yellow')
    for x, y, direction in ((-30.1,.114,1),(-38.86,.033,-1)):
        for side in (-1,1):
            b((x,y,-104.67+.17*side),(.62,.012,.085),'yellow',yaw=direction*side*34)

    m.group('Move02', (-22, 3, -75))
    # Four elements formerly baked into RS26 mesh S28_RSD031.
    for y in (7.6, 10.72):
        b((-21.16,y,-69.69+MARKET_DZ),(4.644,.19,1.03),'stone')
    b((-20.3,17.02,-63.728085+MARKET_DZ),(9.02,.26,11.46383),'stone')
    b((-22.4+COURT_DX,25.24,-34),(8.22,.26,7.82),'stone')
    m.sign((-21.1,3.05,-86.65),2.7,.79,'RECEIVING|BAY  02',style='gold')
    # The old shop becomes a covered depot connected to the original alley.
    # Its fascia interrupts the rooftop sightline from inside the shop.
    for x in (-25.56,-16.32):
        for z in (-69.5,-64,-58.5):
            b((x,1.962,z),(.205,3.69,.205),'metal')
            b((x,.47,z),(.32,.7,.32),'concrete')
            b((x,.81,z),(.33,.085,.33),'yellow')
            m.collision((x,1.962,z),(.32,3.69,.32))
        b((x,3.72,-64),(.24,.24,11.58),'trim')
    for z in (-69.5,-64,-58.5):
        b((-20.94,3.72,z),(9.5,.20,.26),'metal')
        b((-20.94,3.575,z),(2.8,.08,.26),'lamp')
    b((-20.94,3.966,-64),(10,.26,12.28),'panels')
    m.collision((-20.94,3.966,-64),(10,.26,12.28))
    b((-20.94,4.20,-70.04),(10,.64,.18),'dark')
    m.sign((-20.94,4.12,-70.15),7.5,.88,'NORTH DEPOT   /   02',yaw=180,style='green')
    for x in (-24.54,-17.55):
        for z in (-68.4,-65.7,-62.1,-59.8):
            b((x,.218,z),(1.38,.19,1.2),'wood')
            levels = 2 if z in (-68.4,-62.1) else 1
            h = .19 + levels*.61
            m.collision((x,.123+h/2,z),(1.38,h,1.2))
            for level in range(levels):
                b((x,.612+level*.61,z),(1.28,.591,1.08),'wood')
                for side in (-1,1):
                    b((x+.372*side,.612+level*.61,z),(.052,.61,1.1),'trim')
    m.sign((-52.4,2.1355,-11.08),2.04,.94,'EVACUATION|ROAD CLOSED',yaw=180,style='red')

    # Heights correspond to active street meshes, preserving all collision.
    # M35 meets V17 on a different level; separate the stripes at that seam.
    for x,z,depth,top in [(-42.1,-136.58,4.82,.062),(-42.1,-131.5,5.25,.112),
                          (-40,-78,5.8,.089),(-20.9,-78,5.8,.089),(-30.25,-49,7.8,.089)]:
        for side in (-1,1):
            b((x+side*1.39,top+.006,z),(.115,.011,depth),'white')
        for k in range(4):
            b((x-.93+k*.62,top+.006,z),(.30,.011,depth),'white')
