"""Interior B. Finish over the existing stairs, reusing the district material."""


def build(m, scene):
    rails = [e for e in scene if e['name'].startswith('Raked handrail') and
             abs(e['position']['z']-32.9) < .001 and e.get('ActiveSelf', True)]
    assert len(rails) == 8, 'Check stair layout before fitting covers'
    m.group('MeridianStairs', (4.4, 5, 33))
    box = m.box

    def strip(x, y, z, w, depth, key):
        m.quad([(x-w/2, y, z-depth/2), (x+w/2, y, z-depth/2),
                (x+w/2, y, z+depth/2), (x-w/2, y, z+depth/2)], key, (0,1,0))

    def beam(x, y0, z0, y1, z1, w, h, key):
        # Folded sheet over the raking edge, with both sides and closed ends.
        pts = [(x+dx*w/2, y+dy*h/2, z) for y,z in [(y0,z0),(y1,z1)]
               for dx,dy in [(-1,-1),(1,-1),(1,1),(-1,1)]]
        sign = 1 if z1>z0 else -1
        for ids,normal in [([0,1,2,3],(0,0,-sign)),([4,5,6,7],(0,0,sign)),
                           ([1,2,6,5],(1,0,0)),([0,3,7,4],(-1,0,0)),
                           ([0,1,5,4],(0,-1,0)),([3,2,6,7],(0,1,0))]:
            m.quad([pts[i] for i in ids],key,normal)

    for j in range(4):
        x, z0, d = (2.5,29.39,1) if j%2==0 else (6.3,36.41,-1)
        base = .4 + 2*j
        for i in range(10):
            y, z = base + .2*i, z0 + d*.78*i
            lip = z - .395*d
            # Folded edge profile. The existing yellow nosings occur every third step.
            box((x,y-.026,lip-.004*d),(2.967,.061,.029),'metal')
            hi = i%3 == 0
            if not hi:
                strip(x,y+.005,z-.33*d,2.956,.096,'chrome')
            top = y+(.017 if hi else .009)
            strip(x,top,z-.336*d,2.951,.026,'rubber')
            strip(x,top,z-.303*d,2.951,.009,'rubber')
            # Cool recessed riser panels and paired reflective trims.
            for side in (-1,1):
                xx = x+side*1.261
                strip(xx,y+.006,z+.043*d,.049,.609,'warning' if hi else 'stone')
                box((xx,y-.118,lip-d*.005),(.155,.034,.017),'lamp' if hi else 'chrome')
            if j>=2 and i in (2,7):
                # Set flush below the soffit; the lower flights retain over 3 m clearance.
                box((x,y-.332,z),(1.849,.069,.31),'dark')
                box((x,y-.379,z),(1.67,.031,.204),'lamp')
                for dx in (-.657,.657):
                    box((x+dx,y-.395,z),(.024,.019,.253),'metal')

        for s in (-1,1):
            rail = x+s*1.43
            assert any(abs(e['position']['x']-rail)<.002 and
                       abs(e['position']['y']-base-1.93)<.002 for e in rails)
            # The central stringers are wholly inside the stringer gap. The outer
            # flanges stay inside the stair footprint near the enclosing walls.
            xi = x+s*1.49
            lo, hi = z0-d*.37, z0+d*7.386
            beam(xi,base-.225,lo,base+1.763,hi,.106,.424,'dark')
            beam(xi,base+.007,lo,base+1.995,hi,.132,.048,'metal')
            for i in (0,3,6,9):
                z, y = z0+d*i*.78,base+i*.2
                box((rail,y+.035,z),(.14,.067,.169),'metal')
                box((rail,y+.907,z),(.09,.081,.095),'chrome')
                if i in (0,9):
                    box((rail,y+.782,z),(.092,.088,.092),'warning')
            # Continuous secondary rails and accent strip on the existing top rail.
            end = z0+d*7.02
            for dh in (.32,.61):
                beam(rail,base+dh,z0,base+dh+1.8,end,.035,.039,'metal')
            beam(rail,base+1.104,lo,base+3.092,hi,.095,.022,'chrome')
            # Intermediate uprights for each 2.34 m bay.
            for i in (1.5,4.5,7.5):
                box((rail,base+.639+.2*i,z0+d*.78*i),(.032,.696,.044),'trim')

    for j in range(3):
        h = 2.2 + j*2
        edge, back, direction = (36.8,39.12,1) if j%2==0 else (29,26.68,-1)
        z = back - direction*1.09
        box((4.4,h-.166,back+direction*.104),(6.847,.235,.083),'metal')
        for offset in (.31,.616):
            box((4.4,h+offset,back),(6.756,.039,.042),'metal')
        for xx in (2.72,6.1):
            box((xx,h+.49,back),(.064,.986,.071),'trim')
        for xx in (1.052,7.754):
            box((xx,h+.086,z),(.119,.169,2.297),'dark')
            box((xx,h+.497,z),(.082,1.008,.084),'metal')
            box((xx,h+.99,z),(.096,.098,2.282),'trim')
            box((xx,h+.509,z),(.036,.04,2.249),'metal')
        # Visual closure of the gap between the two inner rail returns.
        box((4.4,h+.495,edge),(.909,1.009,.058),'trim')
        box((4.4,h+1.024,edge),(.951,.056,.091),'chrome')
        box((4.4,h+.532,edge+direction*.041),(.705,.635,.035),'grid')
        for xx in (3.934,4.866):
            box((xx,h+.991,edge-direction*.185),(.088,.088,.493),'trim')
        # Strip recessed into each end of the return landing.
        for xx in (2.5,6.3):
            strip(xx,h+.007,edge+.26*direction,2.565,.156,'grid')
            strip(xx,h+.008,edge+.364*direction,2.565,.036,'warning')

    # Shell around the roof door, above the existing lintel aperture.
    for xx in (3.787,8.026):
        box((xx,9.424,28.549),(.142,2.448,.096),'metal')
        box((xx,8.496,28.609),(.141,.565,.041),'dark')
    box((5.922,10.691,28.55),(4.401,.102,.098),'metal')
    box((5.922,10.933,28.602),(1.515,.356,.118),'dark')
    box((5.922,10.933,28.673),(1.412,.26,.031),'green')
    # Lit arrow, legible from the stair with no new fonts or texture.
    m.quad([(5.794,10.92,28.696),(6.05,10.92,28.696),(5.922,11.033,28.696)],
           'lamp',(0,0,1))
    box((5.922,10.875,28.692),(.081,.091,.017),'lamp')
    for z in (30.243,34.827,37.718):
        box((4.4,11.206,z),(6.868,.101,.178),'metal')
        for x in (2.487,6.286):
            box((x,11.13,z),(1.931,.093,.351),'dark')
            box((x,11.076,z),(1.777,.028,.221),'lamp')
