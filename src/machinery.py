from palette import *
M='05 工作阀与管理建筑'

# A reflected sky layer and a few recessed blinds help to read the mullions.
pane=mat('阀站 | 蓝灰镀膜玻璃','527F9A',.136,.55,.74,0,'395D74')
blind=mat('阀站 | 百叶后衬玻璃','73939D',.29,.38)
rendercoat=mat('阀站 | 浅暖分缝墙','EEE8D9',.71,0,.83,.005,'D3D3CB')

def hut(path,x,y,z,l,w,n=2,windows=5):
    b=batch(path,'值班楼 · 结构',.065);g=batch(path,'楼面 · 洞口、窗框及百叶')
    jnt=batch(path,'围护 · 窗楣、披水板和外墙分缝')
    plant=batch(path,'屋面 · 设备基础、排风与检修盖')
    H=n*3.65
    branch=abs(l-13.)<.01
    b.box(rendercoat,(x,y,z+H/2),(l,w,H))
    b.box(deep,(x,y,z+.27),(l+.22,w+.22,.54))
    b.box(light,(x,y,z+H+.22),(l+1.5,w+1.5,.44))
    g.box(pavement,(x,y,z+H+.46),(l+.94,w+.94,.06))
    for d in [-1,1]:
        b.box(rendercoat,(x+d*(l/2+.22),y,z+H/2),(.44,w+1.4,H+.2))
        # Raised U-shaped portal framing the two-storey end, as in pool_tower.
        plane=x+d*(l/2+.44)
        for t in (-1,1):
            b.box(ivory,(plane+d*.162,y+t*(w/2+.33),z+H*.5),(.36,.69,H))
        b.box(ivory,(plane+d*.164,y,z+H-.185),(.364,w,.37))
        for i in range(n*4):
            jnt.box(pavement,(plane+.006*d,y,z+.52+i*.908),(.016,w,.017))
        if d>0 and not branch:
            grip=.366
            for a in (-.5,.5):
                jnt.box(mirror,(plane+d*grip,y+a*.264,z+1.1),(.042,.046,.42))
                for dh in (-.165,.165):
                    jnt.box(steel,(plane+d*(grip-.052),y+a*.264,z+1.1+dh),(.118,.04,.043))
        # End window openings on each side of the service rooms
        for j in range(n):
            h=z+1.99+j*3.65
            for k in [-1,1]:
                v=y+k*w*.245
                if branch:
                    # pool_tower: two square, divided openings at each level.
                    g.box(steel,(plane+d*.037,v,h),(.093,1.99,2.08))
                    for f in (-1,1):
                        g.box(window,(plane+d*.101,v+f*.475,h+.631),(.061,.885,.644))
                        g.box(pane,(plane+d*.101,v+f*.475,h-.352),(.061,.885,1.226))
                    jnt.box(zinc,(plane+d*.171,v,h-1.063),(.315,2.16,.089))
                    jnt.box(steel,(plane+d*.124,v,h+.285),(.073,1.96,.072))
                    continue
                g.box(steel,(x+d*(l/2+.465),v,h),(.092,2.13,2.54))
                for f in [-1,1]:
                    g.box(pane,(plane+.092*d,v+f*.50,h-.373),(.073,.918,1.51))
                    g.box(window,(plane+.082*d,v+f*.50,h+.801),(.06,.918,.684))
                    jnt.box(zinc,(plane+.152*d,v+f*1.042,h),(.174,.079,2.53))
                    jnt.box(steel,(plane+.132*d,v+f*.058,h),(.063,.043,2.35))
                g.box(light,(plane+d*.215,v,h-1.26),(.437,2.4,.17))
                g.box(steel,(plane+d*.141,v,h+.422),(.086,2.07,.088))
                jnt.box(zinc,(plane+d*.177,v,h+1.244),(.234,2.22,.076))
                jnt.box(grille,(plane+d*.368,v,h-1.353),(.056,2.32,.025))
            if abs(l-18.5)<.01:
                # gates_madao: two mirrored bays with a central wall pier,
                # paired narrow lights outside the two wider windows.
                side=y+d*w/2
                g.box(light,(x,side+d*.188,h-.165),(.524,.376,3.65))
                for t in (-1,1):
                    for dist,width in ((1.75,2.17),(4.51,2.17),(6.75,.83),(8.09,.83)):
                        u=x+t*dist
                        g.box(steel,(u,side+d*.043,h),(width,.117,2.29))
                        g.box(pane,(u,side+d*.113,h),(width-.115,.058,2.165))
                        if width>1:
                            g.box(steel,(u,side+d*.154,h),(.066,.065,2.215))
                            g.box(steel,(u,side+d*.154,h+.51),(width,.065,.071))
                        g.box(light,(u,side+d*.17,h-1.179),(width+.17,.355,.125))
            for k in range(windows):
                u=x+l*((k+.5)/windows-.5)
                if branch and j==0 and k==1 and y*d<0:
                    # Keep end elevations clear. Access is on the hoist side.
                    v=y+d*w/2
                    g.box(steel,(u,v+.15*d,z+1.29),(1.96,.34,2.58))
                    for t in (-1,1):
                        g.box(window,(u+.46*t,v+.34*d,z+1.72),(.79,.056,1.16))
                        g.box(zinc,(u+.46*t,v+.34*d,z+.60),(.79,.055,.82))
                        g.box(mirror,(u+.11*t,v+.39*d,z+1.13),(.043,.076,.42))
                    g.box(light,(u,v+.52*d,z+2.75),(2.35,1.18,.16))
                    continue
                g.box(roof,(u,y+d*(w/2+.048),h),(2.18,.1,2.47))
                for f in [-1,1]:
                    g.box(blind if (j+k+d)%6==0 else pane,(u+.51*f,y+d*(w/2+.12),h),(.96,.09,2.25))
                    jnt.box(zinc,(u+1.05*f,y+d*(w/2+.123),h),(.056,.157,2.47))
                jnt.box(zinc,(u,y+d*(w/2+.12),h+1.226),(2.25,.217,.058))
                g.box(steel,(u,y+d*(w/2+.18),h+.33),(2.06,.055,.072))
                g.box(light,(u,y+d*(w/2+.21),h-1.25),(2.4,.43,.13))
            g.box(conc,(x,y+d*(w/2+.11),h+1.62),(l,.22,.2))
        u=x+.19*l*d
        floor_z=z+H+.49
        if branch or abs(y)<12 or abs(y)>72:
            plant.box(joint,(u,y,floor_z+.01),(.032,w+.625,.02))
            continue
        for t in (-1,1):
            plant.box(deep,(u+.92*t,y,floor_z+.097),(.32,1.97,.194))
            plant.box(zinc,(u,y+.842*t,floor_z+.531),(2.68,.118,.677))
            for j in range(4):
                plant.box(grille,(u,y+.92*t,floor_z+.32+.122*j),(2.52,.067,.068))
        plant.box(steel,(u,y,floor_z+.51),(2.52,1.62,.65))
        plant.box(zinc,(u,y,floor_z+.874),(2.75,1.88,.08))
        for t in (-1,1):
            a=u+t*.645
            plant.tube(black,(a,y,floor_z+.91),(a,y,floor_z+.964),.537,16)
            for j in range(7):
                plane_x=a+.136*(j-3)
                plant.box(grille,(plane_x,y,floor_z+.999),(.057,2*sqrt(.52**2-(a-plane_x)**2),.041))
        for t in (-1,1):
            plant.box(joint,(u,y+t*w*.312,floor_z+.008),(l*.37,.035,.016))
        plant.box(joint,(u,y,floor_z+.01),(.032,w+.625,.02))
    # Protective roof, a shallow folded parapet and screened rooftop plant.
    h=z+H
    for d in (-1,1):
        g.box(light,(x+d*(l*.5+.52),y,h+.54),(.18,w+1.13,.32))
        g.box(light,(x,y+d*(w*.5+.5),h+.54),(l+1.19,.18,.32))
        g.box(steel,(x+d*(l*.5+.47),y,h-.91),(.115,.84,.74))
        for j in range(5):
            g.box(zinc,(x+d*(l*.5+.56),y,h-1.17+j*.127),(.084,.76,.052))
        for a in (-1,1):
            g.tube(zinc,(x+a*(l/2-.2),y+d*(w/2+.18),z+.15),
                   (x+a*(l/2-.2),y+d*(w/2+.18),h+.3),.088,8)
        for i in range(n):
            g.box(light,(x,y+d*(w/2+.2),z+3.39+3.65*i),(l,.39,.17))
        g.box(zinc,(x+d*(l*.5+.52),y,h+.725),(.224,w+1.19,.051))
        g.box(zinc,(x,y+d*(w*.5+.5),h+.725),(l+.8,.218,.051))
        for t in (-1,1):
            a=x+t*(l/2-.2);v=y+d*(w/2+.18)
            for i in range(n+1):
                g.box(grille,(a,v,z+.69+i*(H-1.12)/n),(.23,.257,.075))
            g.beam(zinc,(a,v,z+.29),(a,v+.34*d,z+.116),.164)
    if not branch:g.box(zinc,(x,y,h+.62),(.36*l,.36,.21))


def valve(b,x,y,z,scale=1.0):
    """Vertical hydraulic hoist with paired lines and looped hoses at the shoe."""
    def point(u,v,h):return (x+u,y+v,z+scale*h)
    b.box(deep,(x,y,z+.205),(2.57,2.57,.41))
    b.box(steel,(x,y,z+.447),(2.20,2.20,.085))
    for a,c,r,m in [(.49,.63,.93,ruby),(.63,.86,.85,red),(.86,1.24,.61,ruby),
                    (1.24,1.75,.51,mirror),(1.75,2.15,.57,red),
                    (2.15,9.16,.375,red),(9.16,9.39,.47,ruby),
                    (9.39,9.97,.53,red),(9.97,10.98,.631,red),
                    (10.98,11.11,.66,ruby),(11.11,11.17,.56,red)]:
        b.tube(m,point(0,0,a),point(0,0,c),r,28)
    # Mechanical details are modelled as geometry for the close-up views.
    for j in range(8):
        a=pi*(j+.5)/4
        b.tube(zinc,point(.818*cos(a),.818*sin(a),.63),point(.818*cos(a),.818*sin(a),.728),.058,6)
        b.beam(ruby,point(.606*cos(a),.606*sin(a),10.01),point(.606*cos(a),.606*sin(a),10.92),.086,.09)
    for j in (-1,1):
        b.tube(steel,point(.45*j,0,1.92),point(.77*j,0,1.92),.167,10)
        b.tube(zinc,point(.77*j,0,1.92),point(.86*j,0,1.92),.112,10)
        b.tube(red,point(.44*j,.17,2.08),point(.44*j,.17,9.7),.041,6)
        b.tube(ruby,point(.44*j,.17,2.08),point(.19*j,.17,2.08),.072,6)
    for h in (2.21,4.48,6.74,8.98):
        b.tube(ruby,point(0,0,h),point(0,0,h+.064),.466,14)
    for d in (-1,1):
        for t in (-1,1):
            b.tube(zinc,point(d*.887,t*.887,.49),point(d*.887,t*.887,.61),.093,6)
        b.tube(red,point(0,d*.464,1.98),point(0,d*.464,9.87),.059,7)
        b.tube(steel,point(0,d*.464,1.9),point(0,d*.464,2.20),.098,7)
        b.tube(ruby,point(0,0,9.76),point(0,d*.535,9.76),.082,8)
        for h in (4.53,6.78):
            b.box(ruby,point(0,d*.416,h),(.17,.25,.109))
        # Hanging hydraulic hoses with risers and manifold, not closed wheels.
        path=[point(d*.10,d*.52,2.04)]
        for j in range(21):
            ang=.24+j*4.77/20
            path.append(point(d*.52,d*(.46+.728*sin(ang)),2.20-.84*cos(ang)))
        path.extend([point(d*.71,-d*.37,1.54),point(d*.92,-d*.37,.5)])
        for a,c in zip(path,path[1:]):
            b.tube(dark,a,c,.052,6)
        b.tube(steel,point(d*.914,-d*.37,.49),point(d*.914,-d*.37,.86),.091,8)
        b.box(red,point(d*.49,0,1.85),(.25,.45,.59))
        b.tube(steel,point(d*.56,-.035,1.36),point(d*.72,-.035,1.36),.167,12)
        b.tube(ivory,point(d*.722,-.035,1.36),point(d*.736,-.035,1.36),.133,12)
        b.beam(dark,point(d*.742,-.035,1.36),point(d*.742,.031,1.42),.013)
    for j in range(8):
        a=j*pi/4
        b.tube(steel,point(.52*cos(a),.52*sin(a),11.17),point(.52*cos(a),.52*sin(a),11.24),.049,6)


def hatch(r,x,y,L=3.4,W=4.38):
    h=66.8
    r.box(deep,(x,y,h+.096),(L+.18,W+.18,.19))
    r.box(black,(x,y,h+.193),(L,W,.054))
    for a in (-1,1):
        r.box(zinc,(x+a*L*.49,y,h+.25),(.093,W,.09))
        r.box(zinc,(x,y+a*W*.49,h+.25),(L,.093,.09))
    for j in range(13):
        r.box(grille,(x+L*(j-6)/13,y,h+.25),(.109,W-.14,.069))
    for j in range(5):
        r.box(zinc,(x,y+(j-2)*W/5,h+.274),(L-.12,.047,.062))


def cabinet(b,x,y,d):
    b.box(steel,(x,y,66.98),(1.72,1.04,.36))
    b.box(zinc,(x,y,67.91),(1.54,.91,1.61))
    b.box(steel,(x,y,68.77),(1.75,1.08,.12))
    b.box(grille,(x,y+.46*d,67.91),(.04,.04,1.59))
    b.box(steel,(x-.32,y+.47*d,68.21),(.37,.055,.21))
    for j in range(4):
        b.box(grille,(x+.38,y+.49*d,67.43+j*.09),(.45,.052,.043))
    for t,m in enumerate((ruby,hedge,gold)):
        b.box(m,(x-.51+.16*t,y+.485*d,67.96),(.093,.06,.102))


def station(s,path,b,r,v):
    # The two branch towers flank the central branch, as in the plan (fig. 3).
    # Individual frames, walkways and equipment are interpreted from photographs.
    g=batch(path,'启闭机检修栅盖、管汇与动力柜')
    p=batch(path,'圆柱支承 · 柱帽与结构缝')
    w=batch(path,'检修廊道 · 排水、栏座与设备支架')
    def mask(x1,x2,y1,y2,base=65.07):
        b.block(conc,x1,x2,s*y1,s*y2,base,66.8)
        p.block(deck_finish,x1,x2,s*y1,s*y2,66.78,66.84)
        for i in range(1,round((y2-y1)/4)):
            k=y1+(y2-y1)*i/round((y2-y1)/4)
            w.box(deep,((x1+x2)/2,k*s,66.847),(x2-x1-.25,.028,.014))
        for i in range(1,round((x2-x1)/6)):
            k=x1+(x2-x1)*i/round((x2-x1)/6)
            w.box(deep,(k,s*(y1+y2)/2,66.847),(.025,y2-y1-.2,.014))
    def edge(x1,y1,x2,y2):
        a=(x1,s*y1);c=(x2,s*y2)
        rails(r,a,c,66.84,1.18,steel,2.07,.033)
        for h in (67.12,67.72):r.beam(steel,(*a,h),(*c,h),.047)
        r.beam(deep,(*a,66.914),(*c,66.914),.156,.156)
        n=max(1,round(hypot(x1-x2,y1-y2)/2.07))
        for j in range(n+1):
            dx=x1+(x2-x1)*j/n;dy=s*(y1+(y2-y1)*j/n)
            w.box(steel,(dx,dy,67.012),(.184,.19,.06))
        if x1==x2 and abs(y2-y1)>15:
            # Drain runs just inside the safety rail on the long faces.
            dx=x1+(.4 if (abs(x1)<55 and abs(x1)>20)==(x1>0) else -.4)
            w.box(grille,(dx,s*(y1+y2)/2,66.865),(.216,abs(y2-y1)-.3,.026))
            for j in range(n*4):
                w.box(zinc,(dx,s*(y1+.2+(y2-y1-.4)*j/(n*4)),66.886),(.224,.073,.026))
    def pier(x,y,straight=False):
        z=43.6 if y>114.5 else 48.65
        p.tube(conc,(x,s*y,z),(x,s*y,65.11 if straight else 64.37),.785,20)
        if not straight:p.tube(light,(x,s*y,64.36),(x,s*y,65.16),.785,20,1.21)
        p.tube(deep,(x,s*y,z),(x,s*y,z+.56),.963,16)
        for h in (53,57,61):
            p.tube(deep,(x,s*y,h),(x,s*y,h+.029),.796,18)
    def group(x,y,fx,fy):
        for t in (-1,1):
            for k in (-1,1):valve(v,x+fx*t,s*(y+fy*k),66.84)
            hatch(g,x+t*fx,s*y,3.5,fy*1.07)
            cabinet(g,x+t*1.23,s*(y+fy),-s)
            for k in (-1,1):
                for j in range(9):
                    a=x+t*fx+(j-4)*.336
                    w.box(gold if j%2 else steel,(a,s*(y+k*fy+1.47*k),66.894),(.323,.182,.101))
            for j in range(-2,3):
                a=x+t*(fx-1.62)
                c=s*(y+j*fy*.437)
                w.box(zinc,(a,c,66.894),(.42,.15,.096))
                w.box(zinc,(a,c,67.034),(.433,.088,.039))
            for off in (-.135,.135):
                g.beam(zinc,(x+t*1.42,s*(y+fy+off),67.05),
                       (x+t*fx,s*(y+fy+off),67.05),.118)
                g.beam(steel,(x+t*(fx-1.62+off),s*(y-fy),66.96),
                       (x+t*(fx-1.62+off),s*(y+fy),66.96),.108)
                g.beam(zinc,(x+t*(fx-1.62+off),s*(y-fy+off),66.99),
                       (x+t*fx,s*(y-fy+off),66.99),.107)
    for a,c in [(-141,-67),(-50,50),(67,141)]:edge(a,61.89,c,61.89)
    for t in (-1,1):
        x=t*58.5
        mask(x-8.5,x+8.5,62,98)
        b.block(conc,x-8.5,x+8.5,s*62,s*83,48.65,65.07)
        # Concrete joints and scupper elbows on the transverse face.
        for j in (-1,1):
            w.box(deep,(x+4.2*j,s*83.005,56.85),(.033,.021,16.2))
            for u in (64.2,82.25,96.67):
                a=x+8.5*j
                w.tube(grille,(a-.20*j,u*s,65.79),(a+.30*j,u*s,65.79),.125,8)
                w.tube(zinc,(a+.30*j,u*s,65.79),(a+.30*j,u*s,65.18),.108,8)
                w.tube(dark,(a+.30*j,u*s,65.17),(a+.30*j,u*s,65.15),.083,8)
        for h in (53.22,58.12,62.86):
            w.box(deep,(x,s*83.006,h),(16.85,.017,.026))
        group(x,72.6,4.49,6.21)
        for k in (-1,1):
            edge(x+k*8.32,62,x+k*8.32,97.84)
            for h in (53.2,58.1,62.84):
                p.box(deep,(x+k*8.502,s*72.5,h),(.014,20.92,.034))
            for u in (66.77,72.7,78.6):
                p.box(deep,(x+k*8.502,s*u,57),(.014,.029,16.1))
            for y in (87.45,95.55):
                pier(x+5.87*k,y,True)
            cabinet(g,x+6.21*k,s*83.32,s)
        hut(path,x,s*91,66.84,13.,10.8,2,4)
        # A narrow return leads from the two-column frame to the gallery.
        mask(x-2.05,x+2.05,98,105,65.61)
        for k in (-1,1):
            edge(x+k*8.32,97.84,x+k*1.89,97.84)
            edge(x+k*1.89,97.84,x+k*1.89,105.15)
        # Narrow gallery and expansion joints at the crossover.
        mask(min(t*14,x+t*8.5),max(t*14,x+t*8.5),105,109.1,65.61)
        a,c=sorted([t*14,x+t*8.5])
        edge(a,108.91,c,108.91)
        edge(t*14,105.15,x-t*1.89,105.15)
        edge(x+t*1.89,105.15,x+t*8.31,105.15)
        edge(x+t*8.31,105.15,x+t*8.31,108.9)
        for q in (21.2,34.,46.9,60.2):
            pier(q*t,107)
            p.box(conc,(q*t,s*107,65.32),(1.94,3.86,.63))
            p.box(joint,(q*t,s*107,66.847),(.05,4.,.015))

    # Rows visible above the dry floors in pool_madao. The locations and
    # heights below are visual estimates, independent of the gallery supports.
    stops=batch(path,'池内 · 矩形墩列与隔墙短肋（据实景估测）',.055)
    for t in (-1,1):
        for a in (40,77,111):
            for y in (87.3,93.2,99.1,105):
                stops.box(conc,(a*t,s*y,52.87),(1.41,1.64,8.44))
        for a in (37,86):
            stops.block(conc,t*a-.61,t*a+.61,s*104.2,s*111.5,48.65,58.25)
        for a in (19,30,41):
            for j in range(7):
                stops.box(conc,(a*t,s*(119+5.65*j),47.57),(1.27,1.53,7.94))

    mask(-14,14,85,135)
    b.block(conc,-11.5,11.5,s*115,s*134,43.6,65.07)
    for y in (87,96,103,110):
        for x in (-11.65,-3.7,3.7,11.65):pier(x,y)
        p.box(conc,(0,s*y,64.87),(26.3,1.87,.56))
    group(0,123.8,6.27,4.97)
    edge(-13.8,134.8,13.8,134.8)
    edge(-13.8,85.2,13.8,85.2)
    hut(path,0,s*97,66.84,23,11,2,6)
    for k in (-1,1):
        edge(k*13.82,85.2,k*13.82,105)
        edge(k*13.82,109.1 if k<0 else 114.38,k*13.82,134.8)
        if k>0:edge(13.82,109.1,13.82,110.6)
        hatch(g,k*6.18,s*88.1,5.1,2.54)
        cabinet(g,k*10.4,s*110,-s)
    # Open dog-leg stair visible beside the outer hoist support.
    for i in range(4):
        h=58.48+i*2.08
        a,c=(15.,24.) if i%2==0 else (24.,15.)
        y=s*(111.45+1.72*(i%2))
        steps(p,(a,y),(c,y),h,h+2.08,1.55)
        for d in (-1,1):
            p.beam(steel,(a,y+.64*d,h-.195),(c,y+.64*d,h+1.885),.129,.245)
        rails(w,(c-.89,s*110.63),(c+.89,s*110.63),h+2.08,paint=steel)
        rails(w,(c-.89,s*113.92),(c+.89,s*113.92),h+2.08,paint=steel)
        p.box(conc,(c,s*112.27,h+1.95),(1.93,3.52,.26))
        for k in (-1,1):
            p.box(light,(19.5+k*5.28,s*110.58,h+1.04),(.35,.35,2.08))
            p.box(light,(19.5+k*5.28,s*113.93,h+1.04),(.35,.35,2.08))
            if not i:
                p.tube(conc,(19.5+k*5.28,s*110.58,48.65),(19.5+k*5.28,s*110.58,58.48),.33,10)


def machines():
    b=batch(M,'小型液压机组及检修口')
    for s in (-1,1):
        path=M+('/左岸阀站' if s==1 else '/右岸阀站')
        b=batch(path,'阀站排架与交通廊',.067)
        r=batch(path,'立面防护')
        v=batch(path,'工作阀 · 液压启闭器')
        station(s,path,b,r,v)
        for x in (-154,155):
            hut(path,-178 if x<0 else 176,s*80,66.8,15,11.5,2,0)
            for j in range(3):
                c=x+(j-1)*7
                b.box(deep,(c,s*105,67.1),(5.4,5.4,.6))
                v.box(grille,(c,s*105,67.45),(4.98,4.98,.13))
                for k in range(14):v.box(zinc,(c+(k-6.5)*.345,s*105,67.54),(.077,4.97,.095))
            for dx in [-6,6]:valve(v,x+dx,s*69.5,66.8)
        for x in [-140.6,140.6]:
            rails(r,(x,s*64),(x,s*109.04),66.82,paint=steel)
            rails(r,(x,s*112.98),(x,s*114.15),66.82,paint=steel)
        for y in (114,):
            for a,c in [(-186.5,-141),(141,192)]:
                rails(r,(a,s*y),(c,s*y),66.8,paint=steel)
        for x in [-181,176]:
            hut(path,x,s*6,66.8,10,7,2,3)
    # 11 月 12 日现场航拍 nov3：中墩蓝色铺装末端为半圆，两道横带隔开三块
    # 深灰区。位置与宽度按图估计，门机轨基内缘为 |Y|=12.43 m。
    b=batch(M,'中墩 · 深灰铺面与端部盖板')
    c=batch(M,'中墩 · 蓝色环带与横向分区')
    grey=mat('中墩 | 深灰面层','4D5662',.83,0,.48,.005,'404B57')
    blue=mat('中墩 | 湖蓝面层','348AC2',.77,0,.83,.003,'2477B0')
    trim=mat('中墩 | 蓝带浅色收边','8CC2D7',.71)
    seam=mat('中墩 | 铺装接缝','36414D',.84)
    base,top=66.832,66.845
    outer,inner=12.15,8.52
    end=130-outer
    b.block(grey,-140.95,140.95,-12.39,12.39,66.8,base)
    for s in (-1,1):
        c.block(blue,-end,end,s*inner,s*outer,base,top)
        c.block(blue,s*44,s*63,-inner,inner,base,top)
        c.block(trim,-end,end,s*(outer-.13),s*outer,top,top+.006)
        for a,d in ((-end,-63),(-44,44),(63,end)):
            c.block(trim,a,d,s*inner,s*(inner+.13),top,top+.006)
        for x in (44,63-.13):
            c.block(trim,s*x,s*(x+.13),-inner,inner,top,top+.006)
        # Use identical semicircle samples on both boundaries of each strip.
        def arc(r):
            return [(s*(end+r*cos(a)),r*sin(a))
                    for a in (pi*(i/48-.5) for i in range(49))]
        for material,u,v,z,h in ((blue,inner,outer,base,top),
                                  (trim,inner,inner+.13,top,top+.006),
                                  (trim,outer-.13,outer,top,top+.006)):
            c.xy(material,arc(v)+arc(u)[::-1],z,h)
        x=s*136.3
        b.box(steel,(x,0,base+.035),(7.86,4.28,.07))
        for j in (-1,1):
            b.box(light,(x+j*1.91,0,base+.105),(3.76,4.02,.07))
            for k in (-1,1):
                b.box(grille,(x+j*.41,k*1.56,base+.146),(.26,.13,.012))
    for x in range(-112,113,16):
        if 44<=abs(x)<=63:continue
        b.block(seam,x-.022,x+.022,-inner,inner,base,base+.004)


