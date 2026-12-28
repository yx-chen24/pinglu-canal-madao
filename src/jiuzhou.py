"""S81 旧州特大桥，远景级示意。无竣工标高或精确放样数据。

平面取 OpenStreetMap 平陆运河旧州特大桥双幅中心线，转换到 references/local.json
的米制坐标系。广西日报 2024-11-26 一版取轮廓和配色，人民网广西 2024-04-07
https://gx.people.com.cn/n2/2024/0407/c390645-40802078.html
给出全长约 525 m、主跨 260 m、下承式钢管混凝土系杆拱。
桥面高程依模型两岸地形推算，矢高、肋距、构件截面、引跨分配及接线均为近似。
"""
from palette import *
from valley import ground,axis


def distant_bridge():
    # OSM 991463808 / 991463809 的端点分别取中点，用两端连线定位。
    a=Vector((1549.370,-530.500))
    c=Vector((1765.895,-25.065))
    d=(c-a).normalized()
    n=Vector((-d.y,d.x))
    o=(a+c)/2
    for _ in range(14):
        o+=d*((axis(o.x)-o.y)/d.y)
    yaw=atan2(d.y,d.x)
    def pt(u,v,h):
        q=o+d*u+n*v
        return (q.x,q.y,h)
    def land_z(u,v):
        return ground(*pt(u,v,0)[:2])

    path='10 远山与近岸工程边坡/南湛高速 · 旧州特大桥'
    arch=batch(path,'旧州 · 双肋钢管桁拱与横撑 | 主跨260m',0)
    hanger=batch(path,'旧州 · 吊杆与锚座',0)
    sub=batch(path,'旧州 · 主墩与引桥支承',0)
    road=batch(path,'旧州 · S81双幅桥面与接线',0)
    scarlet=mat('旧州特大桥 · 拱肋红','dc2932',.39,.24)
    spans=(-315.,-278.,-243.,-205.,-167.,-130.,130.,170.,210.)
    left,right=spans[0],spans[-1]
    z=max(land_z(u,v) for u in (left,right) for v in (-17,-9,0,9,17))+3.2
    def box(b,m,u,v,h,l,w,t):
        b.box(m,pt(u,v,z+h),(l,w,t),yaw)
    def pipe(b,m,p,q,r,k=6):
        b.tube(m,pt(p[0],p[1],z+p[2]),pt(q[0],q[1],z+q[2]),r,k)

    # 双幅共用桥面，拱脚位置加宽并以主墩帽梁承托。引桥每跨留伸缩缝。
    for i,j in zip(spans,spans[1:]):
        u=(i+j)/2
        box(road,conc,u,0,-.59,j-i-.06,34.8,.96)
        for sign in (-1,1):
            box(road,tarmac,u,sign*8.3,-.055,j-i-.06,15.4,.11)
            box(road,deep,u,sign*8.3,-1.8,j-i-.12,11.7,1.46)
            box(road,light,u,sign*16.98,-.94,j-i-.07,.66,1.16)
    for sign in (-1,1):
        for y in (1.35,14.9):
            box(road,ivory,(left+right)/2,sign*y,.015,right-left,.16,.025)
        for u in range(-311,205,15):
            box(road,ivory,u,sign*8.1,.015,6,.18,.025)
        for y in (0.65,15.83):
            box(road,conc,(left+right)/2,sign*y,.31,right-left,.43,.64)
            box(road,zinc,(left+right)/2,sign*y,1.02,right-left,.15,.17)
            for u in range(-315,211,5):
                box(road,zinc,u,sign*y,.79,.14,.14,.36)
        box(road,light,0,sign*17.36,-1.08,260,2.1,3.05)
    for u in spans:
        main=abs(u)==130.
        end=u in (left,right)
        if main:
            box(sub,conc,u,0,-3.99,9.5,40.8,2.92)
            box(sub,light,u,0,-2.31,10.5,41.8,.46)
        else:
            box(sub,conc,u,0,-3.61,4.3,32.,2.16)
        for sign in (-1,1):
            v=sign*(15.1 if main else 9.)
            base=min(land_z(u,v),land_z(u,v-4),land_z(u,v+4))-4.5-z
            top=-5.45 if main else -4.69
            base=min(top-1,base)
            dim=(8.,6.6) if main else ((4.,18.) if end else (3.5,4.6))
            box(sub,conc,u,v,(base+top)/2,*dim,top-base)
            if main:
                box(sub,deep,u,v,base+2.45,11.,10.,4.9)
                box(sub,light,u,sign*17.35,.28,10.3,5.65,4.75)
                box(sub,conc,u,sign*17.35,3.38,8.6,4.72,1.46)
                sub.beam(conc,pt(u,v,z-13),pt(u,sign*6,z-5.3),7.8,2.55)
    # 每根拱肋为双层四弦杆，分段抛物线。每10米设一对吊杆。
    def rise(u):
        return .5+52.*(1.-(u/130.)**2)
    for sign in (-1,1):
        v=sign*17.35
        for i in range(52):
            u=5*i-130
            a0,a1=rise(u),rise(u+5)
            for side in (-1,1):
                y=v+.96*side
                for k in (0.,4.1):
                    pipe(arch,scarlet,(u,y,a0+k),(u+5,y,a1+k),.61,8)
                k=4.1*(i%2)
                pipe(arch,scarlet,(u,y,a0+k),(u+5,y,a1+4.1-k),.244)
                if not i%2:
                    pipe(arch,scarlet,(u,y,a0),(u,y,a0+4.1),.255)
            for k in (0.,4.1):
                pipe(arch,scarlet,(u,v-.96,a0+k),(u,v+.96,a0+k),.24)
            if i and i%2==0:
                for s in (-1,1):
                    x=u+s*.52
                    pipe(hanger,steel,(x,v,.4),(x,v,rise(x)),.106)
                    pipe(hanger,strut,(x,v,.44),(x,v,1.73),.215)
                box(hanger,scarlet,u,v,.70,2.23,1.3,.63)
                box(hanger,ruby,u,v,a0-.04,2.43,2.3,.69)
    # 桥面以上采用通透桁架式横撑。
    for u in range(-100,101,20):
        h=rise(u)
        for t in (0.,4.1):
            pipe(arch,scarlet,(u,-16.39,h+t),(u,16.39,h+t),.399,8)
        for j in range(10):
            y=-16.39+3.278*j
            k=4.1*(j%2)
            pipe(arch,scarlet,(u,y,h+k),(u,y+3.278,h+4.1-k),.19)

    # 延至两侧山坡。邻接公路方向取 991463807/810 和 991463803/805。
    for station,tangent,length in (
        (left,(Vector((1522.77,-642.935))-a).normalized(),84.),
        (right,(Vector((1875.72,220.875))-c).normalized(),36.)
    ):
        sign=1 if station>0 else -1
        start=o+station*d
        prev=None
        for i in range(9):
            t=i/8
            xy=start+length*t*(d*sign+(tangent-d*sign)*(.5*t))
            # 山侧延至入坡，另一端随地形降低，断面转角与曲线相切。
            h=z if sign>0 else z-10.9*t*t*(3-2*t)
            direction=(d*sign+(tangent-d*sign)*t).normalized()
            normal=Vector((-direction.y,direction.x))
            def ring(w0,w1,h0,h1):
                return [(*(xy+normal*v),h+k) for v,k in
                        ((-w0,h0),(w0,h0),(w1,h1),(-w1,h1))]
            row=(ring(16.,16.,-.14,0.),ring(20.,17.,-10.,-.14))
            if prev:
                road.segment(tarmac,prev[0],row[0])
                road.segment(earth,prev[1],row[1])
            prev=row
