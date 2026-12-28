"""Downstream road crossing. Piers, finishes and traffic are photo-based approximations."""
from palette import *


def build_bridge():
    group = '06 马道枢纽大桥'
    axis, start, end, road = 209., -181., 251., 69.
    cyan = mat('桥面 | 绿色防护栏', '08754C', .46, .18)
    post = mat('桥面 | 深绿立柱', '084832', .51, .17)
    banner = mat('桥面 | 双侧灯旗', 'c9261c', .65, .03)
    curb = mat('桥面 | 淡青灰混凝土', 'CFD1CE', .8, 0, .32, .007, 'AFB7B6')
    yellow = mat('桥面 | 中线', 'EFC244', .64)
    pale = mat('桥面 | 雾蓝车漆', '87ABB7', .3, .34)
    blue = mat('桥面 | 深蓝车漆', '305776', .3, .34)
    scarlet = mat('桥面 | 工程车红', 'BD3934', .34, .2)

    # 广西日报 2025-12-07: 432 × 12 m, two 75 m arms from the central pier.
    # JK2 monitoring procurement indicates a ~30+55+30 m PC unit over the
    # spillway. W and the OSM bridge endpoints put the last pier on
    # the green slope outside the spill channel. The centre is pier 4.
    # The extra metre at each outer end belongs to the approach seat.
    # Intermediate approach spacings, section depths and seats interpreted
    # from ap.png, night.png and inbound_madao, not surveyed chainages.
    right=(-181.,-145.,-110.,-75.)
    main_axes=(-75.,0.,75.)
    left=(75.,105.,135.)
    spill=(135.,165.,220.,251.)
    units=(right,main_axes,left,spill)
    assert right[0]==start and spill[-1]==end and end-start==432
    assert all(a[-1]==c[0] for a,c in zip(units,units[1:]))
    joints=(start+.55,right[-1],main_axes[-1],left[-1],end-.55)
    def soffit(y):
        d = abs(y)
        main = 4.45 * max(0.,1.-max(d-5.15,0.)/57.)**2
        side = sum(1.22*max(0.,1.-max(0.,abs(y-q)-1.6)/20.)**2 for q in spill[1:-1])
        return road-2.45-main-side

    # One continuous shell per unit. The central block sits over both webs
    # without a joint between them or artificial bearings under the cantilever.
    for span,name in zip(units,('右岸引桥','双线船闸 · 2×75 m T 型刚构','左岸引桥','泄水闸 · 变截面连续箱梁')):
        b = batch(group,name,.045)
        rows=set(span)
        if span==main_axes:rows.update((-5.15,5.15))
        if span==spill:rows.update(y+d for y in spill[1:-1] for d in (-1.6,1.6))
        for a,c in zip(span,span[1:]):
            count=math.ceil((c-a)/2.75)
            rows.update(a+(c-a)*i/count for i in range(1,count))
        verts, faces = [], []
        for i,y in enumerate(sorted(rows)):
            low = soffit(y)
            section = [(-6,68.88), (6,68.88), (6,68.46), (5.43,68.46),
                       (3.86,68.03), (3.39,low+.19), (3.2,low), (-3.2,low),
                       (-3.39,low+.19), (-3.86,68.03), (-5.43,68.46), (-6,68.46)]
            verts.extend((axis+x,y,z) for x,z in section)
            n = len(section)
            if i:
                v = (i-1)*n
                for j in range(n):
                    u = (j+1)%n
                    faces.append((v+j,v+u,v+u+n,v+j+n))
        faces += [tuple(reversed(range(n))), tuple(range(len(verts)-n,len(verts)))]
        b.add(curb, verts, faces)

    b = batch(group, '导航墩双薄壁墩 · 引桥桥墩与承台', .072)
    hardware = batch(group,'桥墩 · 分段接缝、支承钢板与落水装置')
    # The 0-block bears on twin blades with a common plinth on the guide wall.
    b.block(curb,axis-3.82,axis+3.82,-6.1,6.1,29.7,33.3)
    for y in (*right[1:],-4.25,4.25,*left,*spill[1:-1]):
        center = abs(y)<10.
        main = abs(y)==75.
        w = 6.20 if center else (5.78 if main else 4.55)
        d = 1.80 if center else (3.3 if main else 2.52)
        top = soffit(y)
        # Footings; upper pedestal and a water stain if they emerge from water.
        b.box(deep,(axis,y,23.75),(w+3.6,d+3.4,3.5))
        b.box(wet,(axis,y,30.55),(w+.05,d+.05,10.1))
        crown = top if center else top-2.22

        def frame(width, depth, z):
            p,q = width/2,depth/2
            t = .20
            return [(axis+x,y+u,z) for x,u in
                    ((-p+t,-q),(p-t,-q),(p,-q+t),(p,q-t),
                     (p-t,q),(-p+t,q),(-p,q-t),(-p,-q+t))]

        if not center and not main:
            for side in (-1,1):
                x=axis+side*2.28
                b.tube(curb,(x,y,35.58),(x,y,crown),.94,18)
                for j in range(1,math.ceil((crown-35.6)/4.5)):
                    h=35.6+j*4.5
                    hardware.tube(deep,(x,y,h),(x,y,h+.029),.951,18)
        else:
            b.segment(curb,frame(w,d,35.6),frame(w,d,crown))
            for j in range(1,math.ceil((crown-35.6)/4.5)):
                h=35.6+j*4.5
                hardware.segment(deep,frame(w+.017,d+.017,h),frame(w+.017,d+.017,h+.029))
        if not center:
            b.segment(curb,frame(w if main else 6.55,d,crown),frame(7.54,d+.4,top-.68))
            b.box(curb,(axis,y,top-.48),(7.54,d+.4,.40))
            for s in (-1,1):
                x=axis+s*2.3
                hardware.box(grille,(x,y,top-.24),(1.31,1.53,.08))
                hardware.tube(dark,(x,y,top-.20),(x,y,top-.09),.59,14)
                hardware.box(strut,(x,y,top-.045),(1.31,1.53,.09))
                for t in (-1,1):
                    for k in (-1,1):
                        hardware.tube(zinc,(x+t*.53,y+k*.631,top-.20),
                                      (x+t*.53,y+k*.631,top-.092),.049,6)
                # Vertical drains turn out around the bearing ledge and return
                # to the side of the shaft. Feet disappear into the podium.
                q=axis+s*((w/2 if main else 3.22)+.21)
                points=[(axis+s*5.16,y,68.14),(axis+s*5.16,y,67.58),
                        (axis+s*3.99,y,67.),(axis+s*3.99,y,crown+.61),
                        (q,y,crown-.43),(q,y,35.41)]
                for a,c in zip(points,points[1:]):hardware.tube(deep,a,c,.126,9)
                for k in range(7):
                    h=37.10+3.88*k
                    hardware.box(joint,(q-.108*s,y,h),(.316,.24,.083))
                    hardware.tube(zinc,(q,y,h-.052),(q,y,h+.052),.142,8)

    b=batch(group,'两端桥台 · 支座、牛腿与接路翼墙',.045)
    # land.py already supplies abutment bodies and road surfaces.
    for y,s in ((start,-1),(end,1)):
        h=soffit(y)
        b.block(curb,axis-5.1,axis+5.1,y,y-1.74*s,h-1.18,h-.24)
        for k in (-1,1):
            hardware.box(strut,(axis+k*2.25,y-.9*s,h-.12),(1.31,1.18,.24))
            x=axis+k*5.73
            b.yz(curb,[(y,50.),(y,68.38),(y-5.9*s,61.8),(y-5.9*s,50.)],x-.32,x+.32)
    b = batch(group, '车行道 · 伸缩缝及缘石', .018)
    b.block(tarmac,axis-4.7,axis+4.7,start,end,68.88,road)
    def rail_sections(s):
        return [(start,end)] if s>0 else [(start,-110.),(-98.,100.),(112.,end)]
    def access(s,y):
        return s<0 and (-109.98<y<-98.02 or 100.02<y<111.98)
    for s in (-1,1):
        for ya,yb in rail_sections(s):
            b.block(light,axis+s*4.7,axis+s*6,ya,yb,68.88,69.19)
            b.block(pavement,axis+s*4.81,axis+s*5.69,ya,yb,69.19,69.22)
            b.block(curb,axis+s*5.69,axis+s*6,ya,yb,69.19,69.38)
        if s<0:
            for y in (-104.,106.):
                b.block(tarmac,202.98,204.31,y-6,y+6,68.862,69.)
        b.block(deep,axis+s*5.94,axis+s*6.01,start,end,68.56,68.62)
        for y in joints:
            b.box(joint,(axis+s*5.21,y,69.222),(.92,.09,.01))
    for y in joints:
        b.box(joint,(axis,y,69.007),(9.4,.16,.014))

    b = batch(group, '双向通行 · 双黄虚线与白色边线')
    for s in (-1,1):
        stripe(b,(axis+.148*s,start+.33),(axis+.148*s,end-.05),69.022,.115,2.45,3.95,yellow)
        b.box(ivory,(axis+4.18*s,22.,69.018),(.137,432.,.019))
        # The public sidewalk is separated by a concrete curb, with a
        # narrower concrete slab joint every metre and a half.
        for i in range(288):
            if access(s,start+.75+i*1.5):continue
            b.box(joint,(axis+s*5.276,start+.75+i*1.5,69.223),(.855,.015,.011))

    # The narrow jade strip on the perimeter is conspicuous in the aerial photos.
    b = batch(group, '桥面安全设施 · 碧绿护栏与排水管')
    for s in (-1,1):
        x = axis+s*5.86
        # Solid lower panels and a narrow, open handrail at eye height.
        n=216
        L=(end-start-.32)/n
        for i in range(n+1):
            y=start+.16+L*i
            if access(s,y):continue
            b.box(post,(x,y,69.956),(.12,.108,1.16))
            b.box(post,(x,y,69.44),(.221,.229,.149))
            if i==n or access(s,y+.5*L):continue
            b.box(cyan,(x,y+.5*L,69.853),(.082,L-.09,.911))
            for j in (-1,1):
                b.box(cyan,(x+.049*j,y+.5*L,70.303),(.025,L-.085,.074))
        for ya,yb in rail_sections(s):b.box(cyan,(x,(ya+yb)/2,70.489),(.155,yb-ya,.129))
        for off,r in ((-.23,.109),(.044,.077)):
            u=axis+s*(5.998+off*.29)
            b.tube(zinc,(u,start,68.28+off),(u,end,68.28+off),r,10)
            for j in range(72):
                h=start+6*j+3.
                b.box(steel,(u,h,68.343+off*.57),(.27,.107,.49-off))
        for h in (.18,.31,.68,.86):
            for ya,yb in rail_sections(s):b.box(cyan,(x,(ya+yb)/2,69.38+h),(.085,yb-ya,.095))
        for i in range(91):
            y=start+.16+i*431.68/90
            if access(s,y):continue
            b.box(cyan,(x,y,69.454),(.238,.253,.148))
            b.box(cyan,(x,y,70.499),(.205,.192,.091))
            b.box(light,(x+.079*s,y,69.914),(.043,.122,.149))
        # Traffic side has a continuous pale cast divider, not an
        # exposed steel highway barrier. Outside rail remains green.
        x=axis+s*4.78
        for k in range(72):
            y=start+k*6.
            if access(s,y+3):continue
            section=[(x+s*u,h) for u,h in ((-.269,69.013),(-.246,69.215),
                       (-.156,69.51),(-.122,70.017),(.166,70.017),(.19,69.112),(.139,69.012))]
            b.xz(curb,section,y+.006,y+5.994)
            b.box(light,(x+.022*s,y+3,70.018),(.275,5.948,.018))
            if k:b.box(joint,(x,y,69.61),(.262,.013,.793))
        x = axis+s*5.16
        b.tube(deep,(x,start,68.14),(x,end,68.14),.117,8)
        for i in range(36):
            y=start+6+i*12
            b.box(zinc,(x,y,68.24),(.28,.13,.35))
            b.box(dark,(axis+4.522*s,y,69.012),(.282,.74,.026))
            for j in range(5):
                b.box(grille,(axis+4.522*s,y+.14*(j-2),69.033),(.284,.059,.029))
            b.tube(grille,(x,y,68.11),(x,y,68.49),.129,8)
            b.box(deep,(axis+s*6.006,y,68.703),(.018,.049,.31))

    b = batch(group, '照明 · 单挑臂道路灯')
    for i in range(18):
        s = 1 if i%2 else -1
        x,y=axis+s*5.52,start+12+i*24
        if access(s,y):y+=10.
        b.box(curb,(x,y,69.55),(.42,.49,.66))
        b.tube(zinc,(x,y,69.88),(x,y,76.56),.107,8,.065)
        b.tube(grille,(x,y,69.88),(x,y,70.57),.153,10,.109)
        b.beam(zinc,(x,y,75.91),(x-s*1.30,y,77.17),.064)
        b.tube(zinc,(x,y,76.54),(x-s*.36,y,76.98),.066,8)
        b.tube(zinc,(x-s*.36,y,76.98),(x-s*1.97,y,77.30),.061,8)
        b.box(steel,(x-s*2.31,y,77.31),(.95,.37,.13))
        b.box(ivory,(x-s*2.31,y,77.232),(.83,.31,.044))
        # Paired narrow red panels below the lamp head. Their small printed
        # lettering cannot be resolved in the photograph.
        if i%2==1 or i in (0,4,12):
            for k in (-1,1):
                for h in (72.92,74.03):
                    b.tube(zinc,(x,y,h),(x+.853*k,y,h),.032,6)
                b.box(banner,(x+.481*k,y,73.475),(.686,.044,1.114))
                b.box(gold,(x+.481*k,y,73.01),(.677,.047,.032))
    from detail import mesh_text,to_mesh
    numbers=[]
    for s in (-1,1):
        x=axis+s*5.31
        y=(end-8.86 if s<0 else start+8.86)
        b.tube(zinc,(x,y,69.21),(x,y,72.63),.059,10)
        b.tube(steel,(x,y,72.33),(x,y-.093*s,72.33),.44,36)
        b.tube(signal,(x,y-.093*s,72.33),(x,y-.119*s,72.33),.436,36)
        b.tube(ivory,(x,y-.119*s,72.33),(x,y-.132*s,72.33),.352,36)
        numbers.append(mesh_text(coll(group),'10',(x,y-.144*s,72.33),
                                 Vector((0,-s,0)).to_track_quat('Z','Y'),.482,dark,None,.004))
    to_mesh(numbers)

    # Short service accesses on the inboard side of the public road.
    # The slopes are visual transitions, not measured road grades.
    b=batch(group,'闸区入口 · 伸缩围栏与接坡')
    for y in (-104.,106.):
        b.block(tarmac,201.46,203.01,y-6,y+6,68.91,69.)
        b.xz(tarmac,[(184.41,66.723),(184.41,66.827),(201.47,69.00),
                      (201.47,68.91)],y-6,y+6)
        b.xz(conc,[(184.41,66.72),(196.11,66.72),(198.73,67.831),(203.44,67.831),
                   (203.44,68.919),(201.423,68.919)],y-5.985,y+5.985)
        for k in (-1,1):
            yy=y+k*5.873
            b.beam(light,(184.61,yy,67.076),(201.47,yy,69.24),.276,.49)
            b.box(light,(202.235,yy,69.24),(1.595,.266,.5))
            b.beam(steel,(184.66,yy,67.872),(201.59,yy,70.084),.081)
            b.beam(steel,(201.59,yy,70.084),(203.175,yy,70.084),.081)
            for j in range(11):
                b.box(steel,(184.66+1.68*j,yy,67.45+j*.219),(.085,.088,.834))
            b.box(post,(202.29,y+5.021*k,69.73),(.324,1.568,1.576))
            b.box(steel,(202.29,y+4.319*k,69.761),(.64,.312,1.632))
            b.box(signal,(202.613,y+4.32*k,70.143),(.041,.174,.274))
            # Close the triangular edge of the approach at deck elevation.
            b.beam(conc,(195.24,y+k*4.71,66.733),(202.83,y+k*4.71,67.95),.46,.66)
        for j in range(21):
            v=y+(j-10)*.426
            for d in (-1,1):
                a=202.25+.141*d
                b.box(black,(a,v,69.87),(.064,.078,1.433))
                b.tube(black,(a,v,69.123),(a+.051*d,v,69.123),.107,8)
                b.tube(gold,(a+.06*d,v,69.123),(a+.071*d,v,69.123),.045,8)
                if j==20:continue
                for g in (-1,1):
                    b.beam(black,(a,v,69.82-g*.538),(a,v+.426,69.82+g*.538),.039)
            b.box(steel,(202.25,v,70.533),(.328,.103,.089))
            b.box(joint,(202.25,v,69.20),(.345,.087,.095))

    # Scale references: two-way traffic with different silhouettes, right-hand drive lanes.
    b = batch(group,'桥上车辆 · 养护车与小客车',.036)

    def vehicle(y,s,paint,kind):
        x = axis+2.12*s
        van = kind=='van'
        truck = kind=='lorry'
        radius = .45 if truck else (.37 if van else .32)
        axle = 2.34 if truck else (1.72 if van else 1.38)
        half = 1.16 if truck else (.98 if van else .91)
        length = 7.38 if truck else (5.42 if van else 4.56)

        def box(m,u,v,h,w,d,t):
            b.box(m,(x+u,y+s*v,road+h),(w,d,t))

        box(dark,0,0,radius+.04,half*1.8,length-.37,.31)
        for side in (-1,1):
            for yy in ((-axle, -axle+1.12, axle) if truck else (-axle,axle)):
                def wheel(r,a,c,m):
                    b.tube(m,(x+side*(half+a),y+yy*s,road+radius),
                           (x+side*(half+c),y+yy*s,road+radius),r,10)
                wheel(radius,-.26,.025,dark)
                wheel(.58*radius,.02,.057,zinc)
            box(ivory,side*half*.72,length/2,radius+.32,.33,.06,.158)
            box(ruby,side*half*.72,-length/2,radius+.32,.34,.055,.15)
            box(dark,side*(half+.085),length/2-.96,radius+.81,.23,.20,.14)
        box(paint,0,0,radius+.31,half*2,length,.57)
        if truck:
            box(paint,0,2.52,1.5,2*half,2.34,1.)
            box(glass,0,2.53,2.36,2*half+.012,2.33,.89)
            box(paint,0,2.53,2.95,2*half+.05,2.39,.29)
            box(dark,0,3.707,1.32,1.52,.06,.57)
            box(steel,0,-1.23,1.05,2.3,4.89,.21)
            box(paint,0,-3.62,1.71,2.3,.14,1.22)
            for t in (-1,1):
                box(paint,t*1.1,-1.24,1.70,.13,4.85,1.25)
                for k in range(5):
                    box(ruby,t*1.184,-3.5+k*1.14,1.7,.065,.107,1.26)
        elif van:
            box(paint,0,-.67,1.55,2*half,4.08,1.56)
            box(glass,0,1.75,1.41,2*half+.02,1.54,.78)
            box(paint,0,1.7,1.94,2*half+.03,1.74,.31)
            box(paint,0,1.75,1.,2*half+.06,1.66,.34)
        else:
            b.segment(glass,[(x+u,y+v,road+.90) for u,v in
                       ((-.87,-1.54),(.87,-1.54),(.87,1.54),(-.87,1.54))],
                      [(x+u,y+v-s*.12,road+1.5) for u,v in
                       ((-.73,-.87),(.73,-.87),(.73,.87),(-.73,.87))])
            box(paint,0,-.12,1.54,1.54,1.88,.105)
            for t in (-1,1):
                b.beam(steel,(x+t*.89,y,road+.9),(x+t*.75,y,road+1.52),.076)

    for entry in [(-134.,1,ivory,'car'),(-73.,-1,pale,'car'),(-32.,1,scarlet,'lorry'),
                  (48.,-1,ivory,'van'),(126.,1,blue,'car'),(176.,-1,ivory,'car')]:
        vehicle(*entry)
