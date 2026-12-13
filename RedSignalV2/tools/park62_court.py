"""Covered reunion point west of the new lift. Ground slab top at 0.114 m."""
from outbreak_props import Frame
from extraction59_park import rect,arrow
from park62_garden import canopy,tree
from geometry import orient
import numpy as np
import random

def build(m):
    m.group('Court62',(10,0,105))
    r=random.Random(6275)
    # Hardstanding ties the north loop to the cross path at z=97. The entire
    # existing block is solid. All wearing surfaces remain within 17 mm of it.
    rect(m,9,.117,106.02,16.44,20.76,'porphyry')
    rect(m,26.4,.118,97.48,18.405,3.72,'porphyry')
    for z in range(14):
        for x in range(10):
            rect(m,1.61+1.641*x,.121,96.396+1.481*z,1.628,1.469,r.choice(['pebble','concrete','pebble']))
    for z in range(3):
        for x in range(12):
            u=17.976+1.528*x
            if 22.57<u<28.03:continue
            rect(m,u,.122,96.258+z*1.23,1.515,1.216,'concrete')
    # Return the walk around the corner and up the eastern side of D. Keep
    # the rougher service strip at the rear. No raised edge at the crossing.
    for z in range(11):
        rect(m,34.43,.125,100.102+1.48*z,2.246,1.469,'concrete')
    for x in (33.374,35.474):
        rect(m,x,.128,107.51,.086,16.216,'grid')
    for x in (19.91,30.69):
        rect(m,x,.123,99.466,5.171,.229,'grid')
    for s in (-1,1):
        # Slatted seat inset along the glazed return, leaving the entire
        # east sidewalk and the front ramp clear.
        b=Frame(m,(25.3+s*6.65,.26,104.12))
        for z in (-1.22,1.22):
            b.box((0,.197,z),(.51,.394,.17),'porphyry')
        for i in range(4):
            b.box((.15*(i-1.5),.448,0),(.139,.109,2.98),'wood')
        m.collision(b.p(0,.246,0),(.59,.501,2.98))
    for x in (7.56,10.46):
        rect(m,x,.125,106.04,.122,20.71,'porphyry')
        rect(m,x,.126,106.04,.042,20.71,'amber')
    for z in (96.57,98.25):
        rect(m,15.89,.125,z,10.82,.13,'porphyry')
        rect(m,15.89,.126,z,10.82,.051,'amber')
    for x in (11.45,12.18,20.65):
        arrow(m,x,.131,97.44,90,'porphyry',1.1)
    # Evacuated family collection point. Forked supports on a raised spine,
    # slim copper fascia, blade roof, underlit slats, slatted seating.
    f=Frame(m,(9.04,.114,105.8))
    for x in (-3.48,3.48):
        for z in (-1.54,1.08):
            f.box((x,.092,z),(.415,.184,.415),'porphyry')
            f.box((x,1.53,z),(.158,3.06,.158),'dark',True)
            f.box((x,.82,z),(.18,.105,.18),'amber')
            f.beam((x,1.89,z),(.73*x,3.1,z),.105,.138,'metal')
            f.beam((x,2.03,z),(x,3.08,z*.16),.105,.138,'metal',(1,0,0))
        f.box((x,3.07,0),(.192,.19,4.98),'dark')
    for s in (-1,1):
        f.box((0,3.097,s*2.45),(9.45,.265,.122),'corten')
        f.box((0,3.202,s*2.454),(9.48,.041,.15),'amber')
        f.box((0,3.044,s*.92),(9.37,.178,.157),'dark')
        f.box((0,2.95,s*.92),(8.82,.033,.078),'lamp')
    for i in range(30):
        f.box(((i-14.5)*.312,3.186,0),(.19,.153,4.805),'wood' if i%6 else 'bark')
    f.box((0,3.101,0),(9.3,.029,4.78),'glass',True)
    f.box((0,2.69,-2.406),(5.5,.574,.126),'dark')
    m.sign(f.p(0,2.69,-2.474),5.38,.501,'D   /   FAMILY REUNION     02',180,'green')
    f.box((0,1.032,0),(6.51,2.07,.19),'dark')
    m.collision(f.p(0,1.04,0),(6.5,2.08,1.15))
    for s in (-1,1):
        f.box((0,1.438,s*.111),(6.39,1.142,.049),'wood')
        for x in (-2.81,0,2.81):
            f.box((x,.254,.343*s),(.16,.467,.392),'dark')
        for j in range(4):
            f.box((0,.501,(.172+.115*j)*s),(6.33,.061,.107),'wood')
        for i in range(6):
            f.box((-2.64+i*1.056,.809,.172*s),(1.015,.409,.069),'wood')
    m.sign(f.p(-1.71,1.74,-.14),2.71,.392,'MISSING PERSONS',180,'black')
    m.sign(f.p(1.49,1.635,-.14),2.69,.608,'D2   ROOF   >|VIA PARK LIFT',180,'gold')
    m.sign(f.p(0,1.52,.14),4.02,.61,'NORTH PARK    /    02',0,'green')
    for j in range(9):
        x=-2.88+j*.286
        m.quad([f.p(x+u,1.28+r0+(j%3)*.04,-.146) for u,r0 in ((.106,.145),(-.106,.145),(-.106,-.145),(.106,-.145))],
               'flyer59' if j%3 else 'letter59',(0,0,-1))
    for x,z,c,a,h in [(6.89,104.84,'corten',8,.674),(7.56,104.5,'green',-27,.44),(12.12,105.1,'wood',14,.392)]:
        bag=Frame(m,(x,.127,z),a)
        bag.box((0,h*.5,0),(.454,h,.28),c)
        bag.box((0,h*.49,-.149),(.353,h*.604,.04),'bark')
        for u in (-.172,.172):
            bag.box((u,h*.504,0),(.038,h+.013,.293),'rubber')
        bag.box((0,h+.05,0),(.17,.096,.051),'dark')
        m.collision(bag.p(0,h*.5,0),(.46,h,.34),a)
    for j in range(16):
        rect(m,8.1+r.random()*3,.128+j*.00014,101.96+r.random()*2.96,.221,.298,
             'flyer59' if j%3 else 'letter59',r.randrange(180))
    # Two trees back the canopy. Broad low beds leave a continuous bypass
    # around the shelter, with a clear axis for the north/south service path.
    for j,(x,z,d) in enumerate(((3.03,111.83,6.59),(14.56,112.06,6.12),(3.21,100.63,3.2),(14.71,100.53,3.11))):
        b=Frame(m,(x,.12,z))
        b.box((0,.227,0),(2.42,.451,d),'porphyry')
        m.collision(b.p(0,.26,0),(2.46,.527,d+.035))
        b.box((0,.477,0),(2.51,.08,d+.04),'stone')
        rect(m,x,.642,z,2.24,d-.28,'soil')
        for i in range(round(4*d)):
            p=b.p(r.uniform(-.79,.79),.62,r.uniform(.49-d*.5,d*.5-.49))
            canopy(m,r,p,.47,r.uniform(.3,.67),.52,'moss' if i%4 else 'reed','bay')
        if j<2:tree(m,r,x,.64,z,5.36+1.14*j,('bay','olive','sage') if j else ('russet','saffron','butter'))
    for x in (20.48,30.12):
        b=Frame(m,(x,.114,98.84))
        b.box((0,.058,0),(.46,.125,.465),'pebble')
        b.box((0,.73,0),(.312,1.44,.31),'dark',True)
        b.box((0,1.37,0),(.321,.171,.32),'lamp')
        b.box((0,1.483,0),(.346,.059,.346),'corten')
        m.sign(b.p(0,.926,-.162),.286,.342,'D',180,'gold')
