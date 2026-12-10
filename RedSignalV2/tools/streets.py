"""RedSignal road fixtures. World coordinates from M1 MCP and the measured surface profiles."""
from math import cos, radians, sin


def changes(a):
    # Keep the originals for rollback. The V23 lamp shares an indivisible mesh
    # with V02, V03 and V07. Recreate all four, moving only the V23 pole.
    old = {"IQAfSdLJ": "RS29 AvenueKit_3_0", "tE7G0hoH": "Pedestrian seating",
           "aOBamL55": "Stop line at evacuation desk"}
    old.update({i: "Broken center line" for i in
                "iRA9XOom rIF3u2ZZ XdUd8jZl EVkpd0mS y8lkAZTk OyND36yH hMPxIOge".split()})
    return {e["id"]: {"ActiveSelf": False} for e in a
            if e["id"] in old and e["name"].startswith(old[e["id"]]) and e.get("ActiveSelf", True)}


def paint(m, x, z, w, d, y, mat="white"):
    m.quad([(x+u*w*.5, y, z+v*d*.5) for u, v in ((-1, -1), (-1, 1), (1, 1), (1, -1))],
           mat, out=(0, 1, 0))


def arrow(m, x, z, y, yaw, turn):
    # White turn pocket arrow. +1 turns to the driver's right.
    c, s = cos(radians(yaw)), sin(radians(yaw))

    def strip(*points):
        m.quad([(x + u*turn*c + v*s, y, z - u*turn*s + v*c) for u, v in points],
               "white", out=(0, 1, 0))

    strip((-.115, -1.5), (.115, -1.5), (.115, .06), (-.115, .16))
    strip((-.115, .16), (.115, .06), (.33, .34), (.22, .57))
    strip((.22, .57), (.33, .34), (.53, .34), (.53, .57))
    strip((.53, -.055), (.53, .965), (1.21, .48), (1.21, .43))


def shelter(m, origin, yaw, route, destination, closed=False):
    """3.8 m shelter with an open boarding side and bench clear of the path."""
    x, y, z = origin
    c, s = round(cos(radians(yaw))), round(sin(radians(yaw)))

    def pt(u, h, v):
        return (x + c*u + s*v, y + h, z - s*u + c*v)

    def box(u, h, v, w, dh, d, mat):
        m.box(pt(u, h, v), (w, dh, d), mat, yaw=yaw)

    # Fascia and layered roof projecting past the windbreaks.
    box(0, 2.51, 0, 3.93, .11, 1.86, "metal")
    box(0, 2.59, 0, 3.84, .06, 1.78, "chrome")
    box(0, 2.49, .95, 3.93, .21, .062, "blue")
    box(0, 2.365, .95, 3.93, .04, .064, "amber")
    box(0, 2.44, .3, 2.68, .035, .13, "lamp")
    m.sign(pt(-.5, 2.495, .99), 2.7, .19, route, yaw=yaw, style="navy")
    for u in (-1.78, -.39, .57, 1.78):
        box(u, 1.23, -.66, .079, 2.46, .10, "metal")
        box(u, .062, -.66, .159, .124, .157, "chrome")
        box(u, 2.39, 0, .065, .103, 1.74, "trim")
    for u in (-1.78, 1.78):
        m.tube(pt(u, 1.98, -.66), pt(u, 2.4, .59), .037, "chrome", sides=6)
        box(u, 1.03, -.145, .05, 1.62, .96, "glass")
        box(u, 1.85, -.145, .09, .06, 1.07, "chrome")
        box(u, .20, -.145, .09, .063, 1.07, "metal")
        box(u, .975, .365, .07, 1.85, .075, "metal")
        box(u, 1.18, -.145, .06, .054, .96, "amber")
        m.collision(pt(u, .94, -.14), (.095, 1.88, 1.06), yaw=yaw)
    box(0, 1.18, -.72, 3.59, 2.10, .046, "glass")
    box(0, .15, -.682, 3.56, .092, .074, "trim")
    box(0, 1.15, -.677, 3.56, .065, .059, "chrome")
    m.collision(pt(0, 1.23, -.68), (3.62, 2.46, .11), yaw=yaw)
    m.collision(pt(0, 2.51, 0), (3.92, .15, 1.86), yaw=yaw)
    # Slatted seat and grab bars; leave the right-hand standing space open.
    for u in (-1.41, -.56, .31):
        box(u, .195, -.215, .075, .39, .39, "metal")
        box(u, .042, -.21, .155, .08, .52, "trim")
        box(u, .636, -.52, .07, .62, .07, "metal")
        m.tube(pt(u, .694, -.52), pt(u, .694, -.057), .029, "chrome", sides=6)
        m.tube(pt(u, .694, -.057), pt(u, .453, -.057), .029, "chrome", sides=6)
    for i in range(4):
        box(-.55, .428, -.425+i*.13, 1.99, .066, .116, "wood")
    for h in (.59, .747, .904):
        box(-.55, h, -.457, 1.99, .126, .052, "wood")
    m.collision(pt(-.55, .332, -.213), (1.99, .664, .58), yaw=yaw)
    # Timetable and line diagram sit behind glazing trim; the stop flag faces both ways.
    box(1.18, 1.456, -.565, 1.075, 1.482, .094, "metal")
    box(1.18, 1.456, -.508, .975, 1.38, .03, "ivory")
    m.sign(pt(1.18, 1.905, -.484), .90, .39, destination, yaw=yaw, style="navy")
    box(1.18, 1.51, -.477, .78, .035, .022, "blue")
    for j in range(5):
        box(.821 + j*.18, 1.51, -.457, .057, .078, .022, "red" if j == 2 else "black")
        box(1.124, 1.348-j*.091, -.476, .72-.069*(j%3), .037, .021, "trim")
    if closed:
        m.sign(pt(-.586, 1.56, -.54), 1.75, .54, "SERVICE SUSPENDED|USE EAST RAIL",
               yaw=yaw, style="red")
    else:
        m.sign(pt(-.586, 1.56, -.54), 1.75, .54, "LAST TRANSFER|11:40 PM",
               yaw=yaw, style="black")
    box(1.55, 2.88, .51, .08, .78, .08, "metal")
    box(1.55, 3.145, .51, .68, .68, .07, "metal")
    for face in (-1, 1):
        m.sign(pt(1.55, 3.145, .553 if face>0 else .467), .635, .635,
               "BUS|07", yaw=yaw if face>0 else (yaw+180)%360, style="green")


def signal(m, x, z, ground, axis, side, reach, board):
    """Street mast with amber outage lenses, a street blade and two signal heads."""
    dx, dz = (side, 0) if axis == "X" else (0, side)
    # +X means the post is west of the road facing incoming southbound traffic.
    fx, fz = -dz, dx
    yaw = {(0, 1): 0, (1, 0): 90, (0, -1): 180, (-1, 0): 270}[fx, fz]

    def pt(u, h, v=0):
        return (x + dx*u + fx*v, h+ground, z + dz*u + fz*v)

    m.tube(pt(0, 0), pt(0, .16), .23, "concrete", sides=8)
    m.tube(pt(0, .16), pt(0, .64), .138, "metal", sides=8)
    m.tube(pt(0, .64), pt(0, 6.25), .093, "chrome", sides=8)
    m.collision(pt(0, 3), (.205, 6, .205))
    m.tube(pt(0, 5.97), pt(reach+.4, 5.97), .082, "metal", sides=8)
    m.tube(pt(0, 5.35), pt(reach*.49, 5.97), .047, "metal", sides=6)
    for u in (.33, 1.83):
        m.box(pt(u, 5.817), (.048, .305, .068), "metal", yaw=yaw)
    m.box(pt(1.1, 5.48), (1.88, .432, .076), "metal", yaw=yaw)
    m.sign(pt(1.1, 5.48, .048), 1.83, .385, board, yaw=yaw, style="green")
    for u in (reach-2.77, reach):
        m.box(pt(u, 5.84), (.065, .24, .084), "metal", yaw=yaw)
        m.box(pt(u, 5.16), (.492, 1.14, .105), "amber", yaw=yaw)
        m.box(pt(u, 5.16, .105), (.38, 1.039, .168), "black", yaw=yaw)
        for j in range(3):
            h = 5.492 - j*.329
            m.tube(pt(u, h, .18), pt(u, h, .229), .116, "amber" if j==1 else "rubber", sides=8)
            m.box(pt(u, h+.136, .277), (.286, .033, .229), "dark", yaw=yaw)


def drain(m, x, z, y):
    paint(m, x, z, .429, .926, y, "metal")
    for j in range(7):
        paint(m, x, z + (j-3)*.12, .326, .065, y+.005, "black")


def hydrant(m, x, z, y):
    for h1, h2, r, mat in [(0,.076,.194,"metal"),(.076,.698,.143,"red"),
                            (.698,.756,.178,"chrome"),(.756,.872,.142,"red"),
                            (.872,.93,.09,"red"),(.93,.98,.045,"metal")]:
        m.tube((x,y+h1,z), (x,y+h2,z), r, mat, sides=8)
    m.tube((x-.247, y+.56, z), (x+.247, y+.56, z), .076, "metal", sides=8)
    m.tube((x, y+.46, z), (x, y+.46, z+.194), .088, "chrome", sides=8)
    m.collision((x, y+.46, z), (.373, .92, .326))


def main_avenue(m):
    m.group("RD_M01", (0, 0, -9))
    for side in (-1, 1):
        paint(m, .12*side, -10.98, .127, 29.85, .084, "yellow")
        # Two through lanes and marked boarding/parking bays, ending before the junction.
        for k in range(5):
            paint(m, side*3.47, -21.2+k*4.78, .11, 2.17, .084)
        for at in (-23.35, .36):
            paint(m, side*4.39, at, 1.96, .118, .084)
        for at in (-20.95, -13.76, -5.79, 2.76):
            paint(m, 8*side, at, 3.735, .021, .195, "trim")
        for at in (-21, -18, -15, -12, -9, -6, -3, 0, 3, 6):
            paint(m, 6*side, at, .21, .031, .214, "trim")
    for at in (-20.3, -7.82, 4.74):
        drain(m, -5.569, at, .081)
    paint(m, 2.98, 4.49, 5.42, .362, .086)
    paint(m, -7.65, 10.715, .35, 5.94, .104)
    paint(m, 7.65, 17.285, .35, 5.94, .104)
    arrow(m, 1.79, 1.78, .085, 0, -1)
    # Poles behind the curb, outside the continuous walking path.
    signal(m, 6.51, 5.41, .19, "X", -1, 5.14, "MERIDIAN AVE")
    hydrant(m, -6.55, -3.87, .19)
    hydrant(m, 6.56, -21.09, .19)
    m.group("RD_BusM01", (0, 0, -11))
    shelter(m, (9.04, .19, -5.43), 270, "07   MERIDIAN AVE", "NORTH|CIVIC PARK", True)
    shelter(m, (-9.04, .19, -16.94), 90, "07   WESTSIDE", "SOUTH|RESCUE STN")
    m.group("RD_BusM12", (-15, 0, 58))
    shelter(m, (-15.47, .15, 59.515), 180, "07   CIVIC PARK", "WEST|CIVIC HALL", True)
    for t in (-19.1, -11.4):
        paint(m, t, 54.78, .118, 2.071, .102)
    for t in (-18.39, -16.3, -14.21, -12.12):
        paint(m, t, 53.77, 1.36, .115, .102)


def checkpoint(m):
    m.group("RD_M06", (-45, 0, -33))
    # The queue uses the northbound lane. Keep the stop line out of oncoming traffic.
    paint(m, -43.042, -5.6, 3.624, .364, .091)
    for z in (-39.16, -57.06):
        paint(m, -43.042, z, 3.624, .346, .091)
    for z in (-33.24, -69.03):
        paint(m, -46.958, z, 3.624, .346, .091)
    for x, z, width in [(-50.62, -51, 3.55), (-39.48, -47, 3.55), (-37.1, -76.5, 2.58)]:
        paint(m, x, z, .341, width, .107)
    # An old yellow dash and the centre gap of the white crossing overlap at -36.2.
    paint(m, -45, -36.2, .239, 2.64, .094, "asphalt")
    for x, z in [(-48.643, -40.57), (-41.357, -60.02), (-48.643,-66.74),
                 (-41.357, -8.12), (-48.643, -27.51)]:
        drain(m, x, z, .085)
    for x, z in [(-40.687, -29.81), (-49.319, -62.48)]:
        hydrant(m, x, z, .182)
    for x, z, angle, side in [(-40.72,-39.84,180,-1), (-49.28,-32.62,0,1)]:
        m.tube((x,.182,z), (x,2.55,z), .039, "chrome", sides=6)
        m.box((x,2.255,z), (.744,.745,.066), "metal")
        m.sign((x,2.255,z+side*.046), .713,.711, "PED|XING", yaw=angle, style="gold")
        m.collision((x,1.36,z), (.093,2.35,.093))


def western_junction(m):
    m.group("RD_V26", (-162, 0, 14))
    # The existing RS29 surface already contains stop bars, double yellow and zebras.
    # No new line over those. Direct traffic into the two turn pockets on approach.
    signal(m, -151.61, 6.99, .143, "Z", 1, 5.34, "WEST LOOP")
    signal(m, -171.97, 21.03, .143, "Z", -1, 5.34, "OUTER BLVD")
    for x, angle, sign in [(-155.7, 90, -1), (-167.66, 270, 1)]:
        arrow(m, x, 14+sign*1.595, .081, angle, -1)
        arrow(m, x, 14+sign*4.721, .081, angle, 1)


def relight_east(m, a):
    kit = next(e for e in a if e["id"] == "IQAfSdLJ" and e["name"] == "RS29 AvenueKit_3_0")
    assert len(kit["colliders"]) == 4, "Recheck eastern lamp cluster before replacement"
    m.group("RD_EastLamp", (149, 0, -118))
    # Pole centers follow the original collision boxes, including the three retained positions.
    for collider in kit["colliders"]:
        x, z = [round(kit["position"][k] + collider["position"][k], 3) for k in "xz"]
        if (x,z) == (137., -83.45):
            x, dx, dz = 133.5, 0, 1
        elif (x,z) == (137.4,-107.5):
            dx, dz = 1, 0
        elif (x,z) == (187.1,-122.375):
            dx, dz = -1, 0
        elif (x,z) == (135.75,-160.05):
            dx, dz = 0, -1
        else:
            raise ValueError("Recheck lamp placement against the latest Studio snapshot")
        m.tube((x, -.04, z), (x, .146, z), .239, "stone", sides=8)
        m.tube((x, .146, z), (x, .766, z), .123, "metal", sides=8)
        m.tube((x, .766, z), (x, 4.93, z), .076, "chrome", sides=8)
        m.tube((x, 4.29, z), (x+dx*.88, 4.88, z+dz*.88), .037, "metal", sides=6)
        m.tube((x, 4.88, z), (x+dx*1.68, 4.88, z+dz*1.68), .064, "chrome", sides=8)
        for h, length, width, finish in [(4.91, .82, .37, "metal"), (4.816, .68, .294, "lamp")]:
            m.box((x+dx*1.9, h, z+dz*1.9), (width,.098,length), finish, yaw=90 if dx else 0)
        m.collision((x, 2.45, z), (.235, 4.9, .235))


def sidewalk_joints(m, a):
    """Add narrow caps and expansion joints only on simple, measured street slabs."""
    for e in a:
        name = e["name"]
        if not (name.startswith(("Collector sidewalk ", "Block sidewalk "))
                and e.get("ActiveSelf") and e.get("visible") and "Box001." in e.get("mesh", "")):
            continue
        x, y, z = (e["position"][k] for k in "xyz")
        w, h, d = (e["scale"][k] for k in "xyz")
        ns = name.startswith("Collector")
        width, length, lateral = (w, d, x) if ns else (d, w, z)
        mid = float(name.split()[2])
        if width < 1.5 or length < 5 or abs(e["rotation"]["y"]) % 180 > .001:
            continue
        gap = abs(lateral-mid) - width/2
        if not any(abs(gap-g) < .015 for g in (3, 4, 6, 6.5)):
            continue
        label = "RD_Walk" + ("W" if x < 0 else "E") + ("S" if z < 0 else "N")
        m.group(label, (-50 if x<0 else 50, 0, -40 if z<0 else 45))
        cap = (width-.167)/2 * (1 if mid>lateral else -1)
        top = y + h*.5
        paint(m, x+cap if ns else x, z if ns else z+cap,
              .157 if ns else length, length if ns else .157, top+.006, "stone")
        count = round(length/2.84)
        for k in range(1, count):
            v = length*(k/count-.5)
            paint(m, x if ns else x+v, z+v if ns else z,
                  width if ns else .018, .018 if ns else width, top+.01, "trim")


def park_crossing(m):
    """V12 raised zebra follows the taper between the two surveyed park walks."""
    m.group("RD_V12", (43, 0, 138))
    # The park paths have top y=.160 and meet the west/east edges of this trapezoid.
    x0, x1 = 38.8701299, 39.8831169
    m.quad([(x0,.16,125.8), (x1,.16,128.4), (86-x1,.16,128.4),
            (86-x0,.16,125.8)], "asphalt", out=(0,1,0))
    m.collision((43,.108,127.1), (2*(43-x0),.104,2.6))
    # Sloped surfaces and short, closely spaced horizontal collision slices.
    # Segment count keeps each collision step below two centimetres.
    for start, end, half, tip, lo, steps in [(125.8,125.,43-x0,4.13,.089,4),
                                              (128.4,129.9,43-x1,3,.049,6)]:
        m.quad([(43-half,.16,start),(43-tip,lo,end),(43+tip,lo,end),(43+half,.16,start)],
               "asphalt",out=(0,1,0))
        for side in (-1,1):
            m.quad([(43+half*side,.16,start),(43+tip*side,lo,end),
                    (43+tip*side,.032,end),(43+half*side,.032,start)], "stone",out=(side,0,0))
        for j in range(steps):
            t = (j+.5)/steps
            h = .16*(1-t)+lo*t-.024
            m.collision((43,.024+h/2,start*(1-t)+end*t),
                        (2*(half*(1-t)+tip*t),h,abs(end-start)/steps))
    for i in range(7):
        paint(m, 43+(i-3)*.84, 127.1, .417, 2.21, .17)
    # Rotate the two tactile strips to follow the slanted road edges.
    for side in (-1, 1):
        m.quad([(43+side*(43-x+u),.169,z)
                for x,z,u in [(x0,125.8,.121),(x1,128.4,.121),(x1,128.4,.516),(x0,125.8,.516)]],
               "amber",out=(0,1,0))
        for j in range(9):
            k = (j+.5)/9
            paint(m, 43+side*(43-x0*(1-k)-x1*k+.319), 125.8+2.6*k, .21,.062,.174,"yellow")
    paint(m, 41.5, 131.45, 2.733,.338,.066)
    for i in range(3):
        paint(m, 43, 133.6+i*5.02,.126,2.05,.067,"yellow")
    for side in (-1,1):
        paint(m, 43+side*2.826, 138.335, .106,16.552,.065)
    m.group("RD_V11", (43, 0, -129))
    # Follow the nine-metre mid-block section, not the twelve-metre flare at the zebra.
    for lo, hi in [(-160.45,-142.9),(-132.52,-104.9)]:
        for side in (-1,1):
            paint(m, 43+side*4.579, (lo+hi)/2,.145,hi-lo,.151,"stone")
            for j in range(1,round((hi-lo)/3)):
                paint(m,43+side*5.78,lo+(hi-lo)*j/round((hi-lo)/3),2.541,.023,.155,"trim")
        for side in (-1,1):
            paint(m, 43+side*4.205, (lo+hi)/2,.102,hi-lo,.067)


def build(m, a):
    main_avenue(m)
    checkpoint(m)
    western_junction(m)
    relight_east(m, a)
    sidewalk_joints(m, a)
    park_crossing(m)
