"""Hand-shaped branching and leaf-cluster surfaces for two-sided mobile diffuse."""
import math
import numpy as np
from geometry import unit,orient
from grove63_atlas import FIELDS
from math import sin,cos,pi,tau

UP=np.array([0.,1.,0.])
TREES=[]
PAL=[('pine63','laurel63','lime63','elm','silver'),('myrtle63','pine63','hedge63','fern','blade2'),
     ('claret63','oak63','sun63','fire','gold'),('oak63','sun63','sun63','gold','dry')]

def radial(a):return np.array([math.cos(a),0.,math.sin(a)])

def limb(m,pts,radii,sides=5,key='bark63'):
    """Taper along a smooth tangent frame. End caps grow inside other geometry."""
    guide=np.array(pts,float)
    rings=[];norms=[]
    for j,(p,r) in enumerate(zip(guide,radii)):
        tangent=unit(guide[min(j+1,len(pts)-1)]-guide[max(j-1,0)])
        if j==0:
            u=unit(np.cross(tangent,UP if abs(tangent@UP)<.88 else [0.,0.,1.]))
        else:u=unit(u-tangent*(tangent@u))
        v=np.cross(tangent,u)
        n=[u*cos(tau*i/sides)+v*sin(tau*i/sides) for i in range(sides)]
        rings.append([p+r*b for b in n]);norms.append(n)
        if j:
            for i in range(sides):
                k=(i+1)%sides
                m.quad([rings[j-1][i],rings[j-1][k],rings[j][k],rings[j][i]],key,n[i]+n[k],
                       [norms[j-1][i],norms[j-1][k],n[k],n[i]])
def blade(m,p,d,l,w,h,key,normal):
    """Bent, tapered leaf attached to a crown margin."""
    a=unit(np.cross(UP,d))*w
    s=p+d*l*.43+UP*(h*.56+w*.48)
    tip=p+d*l+UP*h
    m.quad([p,s-a,tip,s+a-UP*w*.36],key,normal)
def tuft(m,r,point,scale,theta,palette):
    # Smooth lobes are offset, with a non-planar, serrated outer rim. The
    # half-tone lower skirt is visible from the paths and the top from D2.
    axes=orient(math.degrees(theta)); n=7
    center=np.asarray(point)
    offset=theta+r.uniform(-.47,.47)
    rows=[];normals=[]
    for level,radius,altitude,h in [(0,.73,-.52,-.73),(1,1,0,.01),(2,.74,.59,.76)]:
        row=[];ns=[]
        for i in range(n):
            a=offset+i*tau/n+level*.175
            axis=axes@radial(a)
            p=axis*radius*r.uniform(.77,1.26)+UP*(altitude+r.uniform(-.17,.16))
            row.append(center+p*scale)
            ns.append(unit(axis+UP*h))
        rows.append(row);normals.append(ns)
    low=center+UP*(-scale[1]*.89)
    peak=center+(axes@np.array([.193,1.,-.17]))*scale
    for i in range(n):
        j=(i+1)%n
        ns=normals[0]
        m.quad([low,rows[0][j],rows[0][i]],palette[0],-UP,[-UP,ns[j],ns[i]])
        for k in range(2):
            a,b=rows[k:k+2];u,v=normals[k:k+2]
            ink=palette[1] if k else palette[r.choice((0,1,1))]
            m.quad([a[i],a[j],b[j],b[i]],ink,u[i]+v[j],[u[i],u[j],v[j],v[i]])
        m.quad([rows[2][i],rows[2][j],peak],palette[r.choice((1,2))],UP,[normals[2][i],normals[2][j],UP])
        # A short spray at each rim junction breaks up the silhouette. Each
        # leaf starts inside its cluster to avoid loose floating fragments.
        anchor=rows[1][i];out=normals[1][i]
        for t in range(2):
            a=unit(out+np.cross(UP,out)*(t-.42)*1.24)
            blade(m,anchor-.026*out,a,r.uniform(.105,.253),r.uniform(.032,.083),
                  r.uniform(-.142,.16),palette[3+t],unit(out+UP*.64))

def tree(m,r,x,y,z,height,variant,lean=0):
    TREES.append([x,y,z,height,variant])
    colors=PAL[variant]
    h=height
    base=np.array((x,y,z))
    angle=r.random()*tau
    direction=radial(angle)
    def stem(t):
        return base+UP*t*h+np.array([lean*min(1,t/.51),0,0])+direction*(.054*sin(11*t)+.19*max(0,t-.52))
    limb(m,[stem(i) for i in (-.012,.038,.105,.357,.57,.76,.862)],
         np.array([.043,.031,.024,.019,.013,.009,.002])*h,9)
    for i in range(5):
        a=angle+i*tau/5
        direction0=radial(a)
        length=r.uniform(.30,.46)
        limb(m,[stem(.025),base+direction0*.243+UP*.049,base+direction0*length-UP*.031],
             [.083,.056,.012],4)
    for j in range(8):
        angle+=2.399+r.uniform(-.34,.34)
        out=radial(angle);cross=np.cross(UP,out)
        start=.347+j*.054
        k=h*(r.uniform(.173,.253) if j<5 else [.152,.142,.062][j-5])
        p0=stem(start)
        p1=p0+out*k*.38+cross*r.uniform(-.18,.15)+UP*.087*h
        p2=p0+out*k*.76+cross*r.uniform(-.13,.18)+UP*.148*h
        p3=base+out*k+UP*h*min(.871,start+r.uniform(.183,.228))
        limb(m,[p0,p1,p2,p3],[.081,.061,.04,.016],5)
        tip=p1+out*k*.43+cross*k*r.choice((-.45,.45))+UP*.074*h
        limb(m,[p1,tip],[.043,.009],4,'twig')
        # Offset the lower edge up to clear eye height. Branches overlap
        # these crowns, no in-air leaves or orphaned fronds.
        scale=np.array((1.04,.888,.92))*r.uniform(.129,.18)*h
        center=.77*p3+.23*tip
        center[1]=max(y+2.45+scale[1]*.84,center[1])
        if j==7:center[1]=y+h-scale[1]
        tuft(m,r,center,scale,angle,colors)
        if j in (1,3,6):
            limb(m,[p1,p1+(tip-p1)*.70+UP*.37],[.032,.006],3,'twig')
            tuft(m,r,tip+UP*.202,scale*.574,angle+1.7,colors)
    for j in range(14):
        t=r.random()*tau
        a=radial(t);p=base+a*r.uniform(.225,.55)+UP*.013
        blade(m,p,radial(r.random()*tau),r.uniform(.055,.117),r.uniform(.02,.037),.002,
              colors[r.choice((3,4))] if j%3 else 'dry',UP)

def shrub(m,r,x,y,z,w,d,yaw,variant):
    """Meandering centre banks. End leaves curl into the soil beside each drift."""
    short,length=sorted([w,d]);matrix=orient(yaw+(90 if w>d else 0))
    c=np.array([x,y,z])
    P=[('laurel63','pine63','silver','elm'),('pine63','hedge63','blade2','dry'),
       ('claret63','oak63','fire','gold')][variant]
    n=max(1,round(length/r.uniform(1.9,2.65)))
    for k in range(n):
        aa=(k+.052)*length/n-length*.5;bb=(k+.948)*length/n-length*.5
        stations=max(3,round((bb-aa)/.363))
        last=norms=None
        offset=r.random()*tau
        for i in range(stations+1):
            t=i/stations
            dz=aa+(bb-aa)*t
            f=(.21+.79*sin(t*pi)**.64)
            height=r.uniform(.30,.458)*f
            width=min(short*.33,.5)*f*r.uniform(.81,1.16)
            shift=short*.056*sin(offset+5*t)
            row=[];norm=[]
            for j in range(6):
                q=pi*(j/5-.5)
                u=sin(q)*width
                v=cos(q)*height-.018
                a=c+matrix@[u+shift,v,dz+r.uniform(-.039,.039)]
                b=unit(matrix@[sin(q),cos(q),t-.5])
                row.append(a);norm.append(b)
                if j in (1,3,4):
                    for branch in (-.43,.46):
                        e=matrix@[sin(q)*.86,0,branch]
                        blade(m,a-.011*b,e,.134,.039,r.uniform(.029,.103),P[2+(i+j)%2],b)
            if i:
                for j in range(5):
                    m.quad([last[j],last[j+1],row[j+1],row[j]],P[int(j in (1,2,3))],norm[j],
                           [norms[j],norms[j+1],norm[j+1],norm[j]])
            last,norms=row,norm
            if i in (0,stations):
                for j in (1,2,3,4):
                    m.quad([row[0],row[j],row[j+1]],P[0],matrix[:,2]*(1 if i else -1))
