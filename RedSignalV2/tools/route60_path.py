"""One shared ground-level census, including both options approaching Meridian."""
from math import sqrt
from routes import ROUTES
from extraction59_escape import walks as egress
from extraction59_park import walks as park
from extraction59_lift import walks as lobby

RADIUS=12.
PATHS=[ROUTES['market'], ROUTES['street'],
       [(x,z) for x,y,z in egress()[0] if y<.5]+[(x,z) for x,y,z in park()[0][1:]+lobby()[0][1:]]]
_EDGES=tuple(dict.fromkeys((a,b,c-a,d-b,1/((a-c)**2+(b-d)**2))
                           for path in PATHS for (a,b),(c,d) in zip(path,path[1:]) if (a,b)!=(c,d)))
def distance(x,z):
    best=float('inf')
    for a,b,u,v,inv in _EDGES:
        dx,dz=x-a,z-b
        t=min(1.,max(0.,(dx*u+dz*v)*inv))
        best=min(best,(dx-t*u)**2+(dz-t*v)**2)
    return sqrt(best)

def section(x,z):
    if distance(x,z)>RADIUS: return None
    # Planes through the rear door of Minh An and the back of Meridian.
    return 'AB' if z<=-85.075806 else 'BC' if z<=39.9 else 'CD'
