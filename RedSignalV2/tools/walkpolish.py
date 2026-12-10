"""Follow the measured slopes between V17/M35 and M10/M40 instead of
extending a flat decal beneath the ramp. No extra colliders are required.
"""


def build(m, a):
    mesh = {e['id']:e.get('mesh','') for e in a}
    for key,part in {'EnwdCTcs':'Joint013','tOU1npWp':'Joint057',
                     'bCsOvTSz':'Joint041','KtNbTNSh':'Joint060'}.items():
        if part not in mesh.get(key,''):
            raise ValueError('Recheck the slope at ' + key)

    # RS29 baked the three printed panels into separate body parts. The
    # loading door is open and rotated 59 degrees. Only the fixed door has
    # an inscription. The two flank panels face opposite directions.
    scene = {e['id']:e for e in a}
    def panel(key, expected, scale):
        e=scene[key]
        if expected not in mesh[key] or any(abs(t)>.001 for t in e['rotation'].values()):
            raise ValueError('Recheck orientation of '+key)
        if any(abs(e['scale'][t]-s)>.001 for t,s in zip('xyz',scale)):
            raise ValueError('Recheck scale of '+key)
        x,y,z=(e['position'][d] for d in 'xyz')
        if abs(scene['SJ6c0YXw']['position']['x']+37)<.001:
            x,y,z=x-12.5,y-.01,z-10
        return x,y,z

    m.group('MedicLabels',(-49.5,1.7,-112))
    for side,key,suffix in ((-1,'mPg9eAf5','L'),(1,'My4su413','R')):
        x,y,z=panel(key,'Unit04_Flank'+suffix,(.14,1.55,3.4))
        m.sign((x+side*.068,y+.198,z+.08),1.27,.73,'EMS  04|AMBULANCE',
               yaw=side*90,style='navy')
    x,y,z=panel('h0is98vT','Unit04_Rear',(.96,1.58,.11))
    m.sign((x-.01,y-.335,z-.079),.584,.42,'911|EMS',yaw=180,style='red')

    m.group('CrossingRise',(-36,0,-91))
    # The archive top planes rise by 0.14 m/m. Both ends are 11.5 mm
    # above the actual road to match the two existing flat stripe surfaces.
    for axis,profile in (
        (-42.1,[(-134.6071429,.062),(-134.25,.112),(-134.125,.112)]),
        (-30.25,[(-48.1714286,.089),(-47.50,.183)]),
    ):
        for dx,width in ((-1.39,.115),(-.93,.30),(-.31,.30),
                         (.31,.30),(.93,.30),(1.39,.115)):
            left,right = axis+dx-width/2,axis+dx+width/2
            for (z0,h0),(z1,h1) in zip(profile,profile[1:]):
                m.quad([(left,h0+.0115,z0),(left,h1+.0115,z1),
                        (right,h1+.0115,z1),(right,h0+.0115,z0)],
                       'white',out=(0,1,0))
