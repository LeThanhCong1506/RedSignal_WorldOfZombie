"""Perimeter traffic that extends the evacuation toward the less busy edges."""
import numpy as np
import outbreak_layout as layout
from outbreak_cars import draw
from round56_curb import stain
from outbreak_props import Frame
from outbreak_shopfronts import floor_sheet

LAYOUT=[
    ('V22',[(-163.72,-79.11,73,'van','green',1,-1)]),
    ('V24',[(-161.3,-47.55,-79,'sedan','red',3,0)]),
    ('M12',[(-80.1,53.24,-64,'sedan','blue',2,0),(-74.79,54.12,-92,'sedan','ivory',1,1)]),
    ('V31',[(111.72,89.92,96,'sedan','green',2,0)]),
    ('M08',[(98.27,-61.95,352,'van','white',1,-1)]),
    ('M21',[(-144,-37.6,192,'sedan','metal',2,-1)]),
    ('M24',[(116.37,50.82,106,'taxi','yellow',3,0)]),
    ('V35',[(152.32,183.76,-86,'van','blue',1,0)]),
    ('M30',[(-83.86,121.06,68,'sedan','ivory',3,0)])]

def calculate(scene):
    original=layout.INCIDENTS
    try:
        layout.INCIDENTS=original+LAYOUT
        return layout._compute([e for e in scene if not e['name'].startswith('RS56District Traffic')])
    finally:
        layout.INCIDENTS=original

def build(m,scene):
    groups,report,issues=calculate(scene)
    assert not issues,issues
    rng=np.random.default_rng(6732)
    for j,g in enumerate(groups[-len(LAYOUT):]):
        e=g[0]
        m.group('Traffic'+e['road'],(e['x'],0,e['z']))
        for i,c in enumerate(g):
            draw(m,c,48+2*j+i)
            f=Frame(m,(c['x'],c['y'],c['z']),c['yaw'])
            stain(f,.182,1.21,.871,1.364,'slick' if j%2 else 'rub',j+137)
            for n in range(7 if j%3 else 12):
                side=c['door'] or (-1 if j%2 else 1)
                x=side*rng.uniform(.88,1.314);z=rng.uniform(-1.253,1.72)
                floor_sheet(f,x,.005+.00053*n,z,rng.uniform(-90,90),('ticket','news','letter')[(n+j)%3],.139,.19)
