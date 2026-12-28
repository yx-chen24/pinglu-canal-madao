"""Estimated hillside service stair and lined cascade. See observation #5.
The rail-less stair is an appearance reference, not a recommendation for access.
"""
from palette import *
from tailwater import road_section,PATH

p,width=road_section(605.85)
O=Vector(p(width+1.72))
A=Vector(p(width+2.72))-O
B=Vector((A[1],-A[0],0))
rot=atan2(A[1],A[0])
D=3.40
sections=[(-.47,52.169),(1.34,52.293),(22.63,66.69),(25.02,66.7),(39.25,75.87),
          (41.31,75.89),(53.96,82.14),(56.12,82.14)]
def basis(x,y):
    a,b=x-O.x,y-O.y
    return a*A.x+b*A.y,a*B.x+b*B.y

def point(t,u,z):
    a=O+A*t+B*u
    return a.x,a.y,z

def profile(t):
    for (a,c),(b,d) in zip(sections,sections[1:]):
        if t<=b:return c+(d-c)*max(0,(t-a)/(b-a))
    return sections[-1][1]

def lower_to_steps(x,y,g):
    t,u=basis(x,y)
    if -1.8<t<60.:
        e=max(-u,u-D,0.)
        return min(g,profile(t)-.735+.217*max(0.,e-2.3)+max(0.,t-56.,-t)*.483)
    return g

def build_steps(actual):
    b=batch(PATH,'观景坡 · 三级踏步与休息平台')
    c=batch(PATH,'观景坡 · 砌石排水槽与跌坎')
    path=batch(PATH,'观景坡 · 横向步道及跨沟盖板')
    wall=mat('观景坡 · 水泥抹面','beb094',.89,0,1.56,.027,'686551')
    from weather import cast
    cast(wall,'5b5746','9b927b','ddd3bc')
    def steps(t0,t1,count,batch,u,w,offset,thick):
        for j in range(count):
            a=t0+(t1-t0)*j/count; d=a+(t1-t0)/count
            h=profile(d)+offset
            m=wall if u==0 else (deep if j%4==0 else pavement)
            batch.box(m,point((a+d)*.5,u,h-thick*.5),(d-a+.006,w,thick),rot)
            if count>1:
                batch.box(wet,point(a-.004,u,h-.113),(.017,w-.056,.066),rot)
                batch.box(pavement,point(a+.016,u,h-.014),(.043,w-.02,.033),rot)
    for k,((a,z),(d,h)) in enumerate(zip(sections,sections[1:])):
        n=(1,77,1,51,1,33,1)[k]
        steps(a,d,n,b,0.,1.629,0,1.68)
        # Sloping channel floor with occasional check sills.
        base=[point(t,D+q,h0) for t,h0 in ((a,z-.25),(d,h-.25)) for q in (-.54,.54)]
        c.add(wet,base,[(0,1,3,2)])
        c.beam(deep,point(a,D,z-.814),point(d,D,h-.814),1.05,.786)
        if n>1:
            for s in range(1,round((d-a)/1.49)+1):
                t=a+s*(d-a)/(round((d-a)/1.49)+1)
                c.box(pavement,point(t,D,profile(t)-.156),(.356,1.068,.208),rot)
        for obj,centre,w,h0 in [(b,0.,.89,.214),(c,D,.554,.145)]:
            for side in (-1,1):
                y=centre+w*side
                # Open the two stair kerbs where the footpath crosses the
                # landing. The adjacent drain keeps its bearing walls below
                # the underside of the cover slab, with no dam in its bed.
                runs=((a,d,h0),) if k!=4 else ((a,39.34,h0),(39.34,40.96,-.204),(40.96,d,h0))
                for t1,t2,offset in runs:
                    q1=profile(t1)+offset
                    q2=profile(t2)+offset
                    obj.beam(wall,point(t1,y,q1),point(t2,y,q2),.219,.346)
                    obj.beam(deep,point(t1,y,q1-.609),point(t2,y,q2-.609),.207,1.04)
    # The path bridges over the lined drain. Seat its sides in the berm
    # and keep a continuous paved surface above the terrain triangles.
    for a,d in [(-.801,-9.91),(.801,30.82)]:
        prev=None
        n=round(abs(d-a)*3.6)
        for j in range(n+1):
            u=a+(d-a)*j/n
            row=[]
            for off,r in ((-.81,-.64),(-.67,.125),(.67,.125),(.81,-.64)):
                x,y,_=point(40.15+off,u,0.)
                f=min(1.,max(0.,abs(u)-1))
                bridge=max(0.,min(1.,(2.14-abs(u-D))/1.35)) if u>1 else 0.
                adj=75.86+bridge*.073
                base=actual(x,y)
                fade=min(1.,max(0.,abs(u)-4.4)/3.8)
                k=(1.-fade)*max(adj,base+.048)+fade*(base+.034)
                h=75.761+(k-75.761)*f+r+.081*fade
                under=75.842 if abs(u-D)<.842 else min(h,base-.48)
                row.append((x,y,under if abs(off)>.75 else h))
            if prev:
                for i,m in enumerate((deep,wall,deep)):
                    pts=[prev[i],prev[i+1],row[i+1],row[i]]
                    path.add(m,pts if d<0 else pts[::-1],[(0,1,2),(0,2,3)])
                if abs(u-D)<1.38:
                    path.add(wall,[prev[3],prev[0],row[0],row[3]],[(0,1,2),(0,2,3)])
                if j%12==1:path.beam(joint,row[1],row[2],.024,.014)
            prev=row
    # Infill on both sides and the strip between the stair and drain.
    for u1,u2 in [(-.858,-6.8),(1.,D-.56),(D+.598,9.74)]:
        prev=None
        for i in range(225):
            t=.13+i*.25
            row=[]
            for j in range(9):
                g=j/8.
                u=u1*(1-g)+u2*g
                x,y,h=point(t,u,profile(t))
                edge=actual(x,y)
                if u1==1.:
                    h-=.077+.112*sin(pi*g)
                else:
                    h=(h-.118)*(1-g)+(edge+.184)*g
                    if j==8:h=edge-.23
                if 39.21<t<41.09:h=min(h,75.86,edge-.081 if abs(u)>5.15 else 75.86)
                row.append((x,y,h))
            if prev:
                for j in range(8):
                    loop=[prev[j],row[j],row[j+1],prev[j+1]]
                    c.add(grass,loop if u2<u1 else loop[::-1],[(0,1,2),(0,2,3)])
            prev=row
    return b
