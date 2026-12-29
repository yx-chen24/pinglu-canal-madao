"""Madao approach channels and emergency release. Design axes per figs. 3,8.
Fenders, gangways and industrial finishes are visual approximations.
"""
from locks import *
import tailwater
CIV='07 引航与泄水建筑'
extent=740

def _mast(path,x,y,h,s):
    """Floodlights. Main positions interpreted from two opposed views, not survey data."""
    m=batch(path,'引航道 · 高杆照明与检修套环',.012)
    m.box(light,(x,y,h+.15),(.95,.95,.31))
    m.tube(zinc,(x,y,h+.302),(x,y,h+.41),.415,16)
    m.tube(ivory,(x,y,h+.41),(x,y,h+19.97),.206,16,.105)
    for q in (1.02,8.55,15.26,19.61):
        m.tube(zinc,(x,y,h+q),(x,y,h+q+.097),.256-.00575*q,16)
    for k in range(8):
        t=k*pi/4
        a,b=x+.345*cos(t),y+.345*sin(t)
        m.tube(steel,(a,b,h+.405),(a,b,h+.465),.032,6)
    for d in (-1,1):
        c=h+19.7
        m.beam(zinc,(x,y,c-1.36),(x+d*1.25,y,c),.074)
        m.box(ivory,(x+d*.835,y,c),(1.67,.21,.141))
        for j in (0,1):
            u=x+d*(.399+j*.787)
            m.box(ivory,(u,y,c+.376),(.716,.418,.595))
            m.box(glass,(u,y-s*.214,c+.376),(.625,.038,.498))
            m.box(zinc,(u,y-s*.078,c+.718),(.77,.59,.079))
            for k in range(-2,3):
                m.box(light,(u+k*.115,y+s*.244,c+.36),(.051,.077,.48))

def _berth(path,p,end,s,h,z,base):
    d=1 if p>0 else -1
    b=batch(path,'停泊墩 · 横梁与承台',.045)
    t=batch(path,'橡胶护舷、系缆桩和工作梯')
    f=batch(path,'靠泊段检修栈桥与高杆灯')
    # 325 m berthing reach. 13 bollard stations per bank and reach.
    last=p+325*d
    b.block(light,p,last,s*83.5,s*86.35,h-.61,h)
    for y in (83.84,85.94):
        b.block(conc,p,last,s*(y-.18),s*(y+.18),h-1.01,h-.61)
    b.block(pavement,p,last,s*83.84,s*86.18,h,h+.042)
    for a,c in [(0,302),(306,325)]:
        rails(t,(p+d*a,s*86.15),(p+d*c,s*86.15),h+.04,paint=zinc,pitch=2.17,rad=.036)
    if p>0:
        # Solid rectangular knuckle at the transition from solid guide wall
        # to the first open bay. The light is on the NEXT flared pier.
        b.block(conc,p-3.47,p+4.21,83.50*s,87.61*s,base-.16,h-.15)
        b.block(light,p-3.47,p+4.21,83.49*s,87.63*s,h-.15,h+.058)
        b.block(wet,p-3.47,p+4.21,87.61*s,87.64*s,z-.42,z+.19)
        for y in (83.60,86.14):
            for i in range(1,149):
                u=p+i*2.16
                if 301<u-p<307:continue
                if y<84 and abs((u-p-2+12.5)%25-12.5)<2.4:continue
                t.box(zinc,(u,s*y,h+.551),(.086,.087,1.035))
                t.box(light,(u,s*y,h+.11),(.17,.177,.187))
        for j in range(13):
            for v in (.53,1.084):
                t.beam(zinc,(p+4.41+j*25,83.61*s,h+v),(p+24.61+j*25,83.61*s,h+v),.075)
    for i in range(13):
        u=p+d*(2+i*25)
        b.box(deep,(u,s*85.5,base-.91),(6.6,6.6,2.8))
        if p>0:
            # Splayed pier sides on the non-berthing face in the user image.
            def row(z,w,far):
                r=[(u-w,83.5*s,z),(u+w,83.5*s,z),(u+w,far*s,z),(u-w,far*s,z)]
                return r if s==1 else r[::-1]
            b.segment(conc,row(base,3.88,90.25),row(z-.42,3.02,87.88))
            b.segment(light,row(z-.42,3.02,87.88),row(h-.71,2.06,86.57))
            b.segment(wet,row(z-.41,3.043,87.908),row(z+.14,2.91,87.739))
        else:
            b.box(conc,(u,s*85.41,(base+h-1.55)*.5),(4.36,3.82,h-1.55-base))
        b.box(light,(u,s*85.38,h-1.145),(4.70,3.8,1.095))
        b.box(wet,(u,s*83.46,z-.4),(4.37,.13,1.75))
        # 6月未注水的靠船墩正面为深色整幅板，编号、爬梯和竖向护舷在外。
        t.box(strut,(u,s*83.396,(z+h-3.75)/2),(3.86,.154,h-z+2.33))
        for row in range(3):
            t.box(steel,(u,s*83.292,z-.92+row*1.35),(2.97,.088,.17))
        for k in (-1,1):
            x=u+1.24*k
            t.box(steel,(x,s*83.33,z+.52),(.82,.33,5.24))
            t.box(dark,(x,s*83.07,z+.52),(.68,.33,5.10))
            for j in (-1,1):
                t.box(grille,(x+.235*j,s*82.9,z+.5),(.063,.024,4.79))
        t.box(panel,(u,s*83.21,h-1.11),(1.21,.12,.88))
        t.box(steel,(u,s*84.28,h+.1),(1.24,1.05,.15))
        t.tube(steel,(u,s*84.28,h+.1),(u,s*84.28,h+.85),.23,12)
        t.tube(gold,(u-.52,s*84.28,h+.79),(u+.52,s*84.28,h+.79),.165,10)
        if i%3==0:
            for j in (-1,1):t.box(zinc,(u+j*.31,s*83.06,z+1.22),(.074,.08,6.58))
            for j in range(20):t.box(zinc,(u,s*83.06,z-1.84+j*.32),(.65,.08,.051))
        if i in ((1,6,11) if p>0 else (1,5,9)):
            _mast(path,u-1.29*d,s*85.41,h+.04,s)
        for v in (u-1.94,u+1.94):t.box(joint,(v,s*85.01,h+.049),(.065,2.28,.015))
    # Count the end bearing as part of the final pier. Carry the deck on
    # twin downstand beams beyond the last numbered bollard.
    # End of trestle anchored on a full pier. The sole lateral bridge lands
    # beyond the spillway confluence, never in the open water of that branch.
    b.block(conc,last-d*3.7,last,83.5*s,86.62*s,base-1,h-.60)
    u=p+304*d
    b.block(conc,u-2,u+2,s*99.5,s*104.8,base-1,h-.74)
    b.block(pavement,u-1.81,u+1.81,s*86.34,s*105.7,h-.75,h+.04)
    for k in (-1,1):
        x=u+1.65*k
        rails(f,(x,s*86.34),(x,s*105.6),h+.045,paint=zinc)
        f.box(steel,(x,s*93.73,h-1.02),(.28,14.86,.59))
        for j in range(16):f.box(gold if j%2 else dark,(x,s*(86.85+j*1.17),h+.11),(.26,1.16,.134))
    # Navigation marker on the inclined training wall return.
    x=p-d*2.4
    f.box(light,(x,s*84.64,h+.25),(1.30,1.30,.5))
    for i in range(6):
        f.tube(steel if i%2 else ivory,(x,s*84.64,h+.5+i*.65),(x,s*84.64,h+1.15+i*.65),.21,10)
    f.box(dark,(x,s*84.64,h+4.69),(.49,1.02,.78))
    f.tube(red if s>0 else hedge,(x,s*84.64,h+5.08),(x,s*84.64,h+5.57),.24,10)

def _split(path,x,d,z,h,base,L):
    # Rounded nose is included in the 127.058 / 112 m total length.
    up=d<0
    b=batch(path,'辅导航墙 · 弧形端头与横系梁',.055)
    v=batch(path,'辅导墙 · 柱列及分段基槽',.04)
    t=batch(path,'辅导墙 · 压顶与沉降缝')
    R=4.7
    toe=x+d*(L-R)
    def half(f):return 20-(20-R)*f
    bot=52.8 if up else 29.
    # 图8中 53.48 m 为上闸首侧实体段，透空高度从13.8 m降至3 m。
    # 下游图文按14段自端头编号，9至14段的底板顶高程26，1至5段降至23。
    f0=53.48/(L-R) if up else 0.
    def bed(q):
        return (39+min(10.8,max(0,q-66)/4)) if up else (26-min(3,max(0,q-48)/8))
    for s in (-1,1):
        def pt(f,off=0):
            return (x+f*(toe-x),s*(half(f)-off))
        b.xy(conc,[pt(0),pt(1),pt(1,1.86),pt(0,2.6)],bot,h-.18)
        b.xy(light,[pt(0),pt(1),pt(1,1.86),pt(0,2.6)],h-.18,h)
        if up:
            v.xy(deep,[pt(0),pt(f0),pt(f0,2.25),pt(0,2.6)],39,bot)
        t.xy(wet,[pt(0,-.01),pt(1,-.01),pt(1,.025),pt(0,.025)],z-.75,z+.65)
        for i in range(1,16 if up else 14):
            f=i/(16 if up else 14)
            a,c=pt(f,-.035),pt(f,1.86)
            t.beam(joint,(*a,h+.008),(*c,h+.008),.073,.025)
            t.box(joint,(*a,(bot+h)/2),(.114,.12,h-bot))
        rails(t,pt(0,.65),pt(1,.65),h,1.03,zinc if not up else steel,2.23,.035)
        if not up:
            for q in range(2,107,2):
                xx,yy=pt(q/(L-R),.65)
                t.box(deep,(xx,yy,h+.033),(.19,.17,.066))
            for q in range(4,105,8):
                xx,yy=pt(q/(L-R),2.6-.74*q/(L-R))
                t.box(deep,(xx,yy,(h+z)/2),(.074,.085,h-z))
        for j in range(13 if up else 14):
            f=(55.5+j*5.42 if up else 3.5+j*7.7)/(L-R)
            a,c=pt(f,1.06)
            elev=bed(abs(a-x))
            v.tube(conc,(a,c,elev-.22),(a,c,bot+.07),.75,16)
            v.tube(deep,(a,c,elev-.12),(a,c,elev+.41),1.02,16,.79)
    # Curved nose, outside face only. No cap surface extends beyond the design length.
    arc=[(toe+d*R*cos(i*pi/24),R*sin(i*pi/24)) for i in range(-12,13)]
    b.xy(conc,arc,bot,h)
    t.xy(wet,[(toe+d*(R+.013)*cos(i*pi/24),(R+.013)*sin(i*pi/24)) for i in range(-12,13)],z-.75,z+.66)
    if R>.65:
        n=12
        curve=[(toe+d*(R-.65)*cos(pi*i/n),(R-.65)*sin(pi*i/n)) for i in range(-6,7)]
        for i,(u,yy) in enumerate(curve):
            if i not in (0,n):
                t.box(steel,(u,yy,h+.515),(.092,.092,1.03))
            if i>0:
                for j in (.49,1.03):t.beam(steel,(*curve[i-1],h+j),(u,yy,h+j),.089)
    # 上游仅端部透空段有密排横梁，靠闸首的槽内是连续水面。
    # 广西日报 9/6 顶视、11/12 侧视。下游另用6月下游现场照片。
    locations=[54.2+6.40*j for j in range(11)] if up else [28.8,37.1,45.05,52.01,58.71,60.43,67.89,75.25,81.1,86.4,91.45,96.65,101.82,106.18]
    for q in locations:
        f=q/(L-R);u=x+d*q
        a=half(f)-1.63
        if up:
            b.box(light,(u,0,h-1.1),(1.08,2*a,2.07))
        else:
            # Ties observed from the road bridge. A construction joint creates
            # a close pair. Sloped corners carry into the inboard faces.
            width=.95 if 58<q<61 else 1.40
            b.box(conc,(u,0,h-1.673),(width,2*a,3.01))
            b.box(light,(u,0,h-.112),(width+.047,2*a,.128))
            for s in (-1,1):
                for dy in (.74,1.09):
                    y=s*(a-dy)
                    t.tube(grille,(u,y,h-.07),(u,y,h-.036),.047,7)
                t.box(joint,(u,s*(a-.38),h-.049),(width+.08,.031,.017))
                b.yz(conc,[(s*a,h-3.09),(s*(a-.88),h-3.09),(s*a,h-4.16)],u-width/2,u+width/2)
            if 42<q<96:
                t.tube(deep,(u-.04,.2,h-.059),(u-.04,.2,h-.041),.185,16)
                t.tube(grille,(u-.04,.2,h-.041),(u-.04,.2,h-.034),.117,16)
    if up:
        v.xy(deep,[(x,-20),(toe,-R),(toe,R),(x,20)],37,39)
    else:
        # Common sloped floor. The approach bed is recessed below the rows
        # of columns, so the horizontal slab cannot cover their lower ends.
        for q0,q1 in ((0,48),(48,72),(72,L-R)):
            cp=[]
            for q in (q0,q1):
                y=half(q/(L-R));xx=x+d*q
                cp.append([(xx,-y,21.),(xx,y,21.),(xx,y,bed(q)),(xx,-y,bed(q))])
            v.segment(deep,*cp)
    if up:
        for i in range(3):
            p=53.48+12.52+14.4*i
            r=14.4
            off=39+3.6*i
            w=half(p/(L-R))
            v.xz(conc,[(x+d*p,38.99),(x+d*p,off),(x+d*(p+r),min(49.8,off+r/4)),(x+d*(p+r),38.99)],-w,w)
        v.block(conc,x+d*109.2,toe+d*4.7,-4.7,4.7,39,49.8)
    # Transverse footing below the nose carries both terminal shafts.
    if not up:
        v.block(deep,toe,toe+4.7,-4.7,4.7,21,23)
    for u in (-1.95,1.95):
        v.tube(conc,(toe,u,bed(L-R)-.28),(toe,u,bot+.05),.75,16)

def upper_island():
    # Smooth curved planted edge in the north approach (Nov 12 image).
    # Coordinates interpreted on the 177 m reach, not set-out points.
    return [(-204-177*i/26,86.05+80.86*(1-(i/26)**2.23)**.72) for i in range(27)]

def channels():
    for up in (True,False):
        path=CIV+('/上游引航道' if up else '/下游引航道')
        b=batch(path,'主导航墙与停泊段',.045)
        t=batch(path,'护砌、分缝与滨水检修道')
        x,d,z,h,base,L=(-204,-1,UP,66.8,49.8,127.058) if up else (196,1,DN,39.5,26.,112.)
        end=d*extent;p=x+177*d
        # Same outer graded strip as land.py. A single water surface avoids
        # coplanar overlaps where the diversion rejoins the main channel.
        far=-540
        if up:
            edge=[(x,-54),(p,-83.5),(p,-101),(end,-101),(end,101),(far,101),(far,98),(p,86),(p,83.5),(x,54)]
        else:
            # Exposed water at both flanks of the island. The high channel
            # footprint is excluded from the downstream stage.
            edge=[(x,-101),(end,-101)]
            edge += [(u,tailwater.shore(u)+.70) for u in range(740,195,-4)]
            edge += [(196,209.44),(297,209.44),(297,171.6),(196,171.6)]
        w=batch(WATER,'上游引航道 62.10' if up else '下游引航道 35.00')
        w.xy(aqua,edge,base,z)
        # Leave the main upstream support trench free below the auxiliary wall.
        if up:
            for s in (-1,1):
                b.xy(floor,[(x,s*20),(x,s*54),(p,s*83.5),(p,101*s),
                            (end,s*101),(end,0),(x-127.058,0),(x-127.058,s*4.7)],base-2,base)
            b.block(floor,x-127.058,x,-20,20,35,37)
        else:
            for s in (-1,1):
                b.xy(floor,[(x,s*20),(x,54*s),(p,83.5*s),(p,101*s),
                        (end,101*s),(end,0),(x+L,0),(x+L,s*4.7),(x+L-4.7,s*4.7)],base-3,base)
        for s in (-1,1):
            v=p if s<0 else (-539 if up else 634)
            b.yz(pavement,[(s*87,base),(s*101,h),(s*105,h),(s*105,base-3),(s*87,base-3)],v,end)
            for i in range(0,abs(end-v),9):
                t.beam(deep,(v+i*d,s*87,base),(v+i*d,s*101,h+.08),.11,.13)
            _berth(path,p,end,s,h,z,base)
            # Pale return wall against the inclined approach. Guide fender bars
            # and exposed upper edge follow a true 1:6 line on both banks.
            # Above-water finish on upstream main walls is blue-grey in the
            # dry June view as well as the November commissioning photograph.
            main=[(x,54*s),(p,83.5*s),(p,86*s),(x,57*s)]
            b.xy(conc,main,base-3,h-.14)
            b.xy(light,main,h-.14,h)
            if up:
                lining=mat('上游主导航墙 · 灰蓝色护面 '+str(s),'577385',.68,.15,.34,.006,'415e72')
                t.beam(lining,(x,s*53.98,z+.9),(p,s*83.48,z+.9),.099,6.35)
            t.beam(wet,(x,s*54,z-.26),(p,s*83.5,z-.26),.08,1.68)
            t.beam(deep,(x,s*54,h-.58),(p,s*83.5,h-.58),.05,.22)
            rails(t,(x,s*55.6),(p,s*85.10),h,paint=zinc if not up else steel,pitch=2.20,rad=.038)
            if not up:
                u=x+77.
                m=56.2+(u-x)/6
                # Under-lamp corbel projects on the outside of the guide.
                for off in (-.96,.96):
                    t.yz(conc,[(s*(m-.11),h-4.6),(s*(m+1.45),h-2.77),
                               (s*(m+1.45),h-.52),(s*(m-.11),h-.52)],u+off-.24,u+off+.24)
                t.box(conc,(u,s*(m+.47),h-.29),(2.64,2.2,.58))
                t.box(light,(u,s*(m+.51),h+.041),(2.75,2.19,.098))
                _mast(path,u,s*(m+.37),h+.09,s)
                for k in range(1,85):
                    q=k*(177/85)
                    t.box(zinc,(x+q,s*(54.18+q/6),h+.489),(.079,.081,.985))
                for dz in (.46,.964):
                    t.beam(zinc,(x,54.18*s,h+dz),(p,83.68*s,h+dz),.067)
                for j in range(1,22):
                    q=j*8.
                    m=56.90+q*(29./177.)
                    t.box(deep,(x+q,s*m,h-1.7),(.058,.29,3.26))
                    for rZ in (h-1.11,h-2.23):
                        t.tube(grille,(x+q+1.67,s*(m+.284),rZ),(x+q+1.67,s*(m+.44),rZ),.080,9)
                # Partition concrete meets the trestle with an unobstructed passage.
                t.beam(wet,(x,57*s,z+.09),(p,86*s,z+.09),.063,.485)
            for i in range(1,30):
                y=54+i;u=x+6*d*i
                t.box(joint,(u,s*y,(h+z-1)/2),(.087,.084,h-z+1))
                if i%2==1:
                    t.box(strut,(u,s*(y-.062),z+.71),(.27,.20,5.33))
            # Keep the grass back from the spillway. A tapered slope replaces
            # the flat downstream fill seen in the first version.
            if not up:
                # Both main guide walls stand free above the impounded approach.
                continue
            outer=164
            if s<0:
                side=[(x,s*outer),(x+33*d,s*outer),(x+105*d,s*116),(p,s*103)]
            else:
                side=upper_island()
            inside=[(x,57*s),(p,86*s)]
            wedge=inside+side[::-1]
            if s>0 and up:
                # Planted wedge falls from the lock guide wall to a low curved
                # perimeter sill. The sill is distinct from the two wing walls.
                b.xy(conc,wedge,base-8,z+.31)
                for a0,a1 in zip(side,side[1:]):
                    row=[]
                    for xx,yy in (a0,a1):
                        inner=57+(-204-xx)*29/177
                        row.append([(xx,inner,z+.31),(xx,inner,h-.064),
                                    (xx,yy,z+.69),(xx,yy,z+.31)])
                    t.segment(grass,*row)
                b.block(conc,-210,-203.99,57,86,48,h-.05)
            else:
                b.xy(conc,wedge,base-8,h-.30)
                t.xy(grass,wedge,h-.30,h-.055)
            for a,c in zip(side,side[1:]):
                if up and s>0:
                    t.beam(light,(*a,z+.72),(*c,z+.72),1.13,.26)
                else:
                    t.beam(light,(*a,h-.10),(*c,h-.10),1.95,.23)
            for i in range(7):
                q=9+i*24
                if i==3:
                    _mast(path,x+d*q,s*(56.11+q/6),h,s)
        _split(path,x,d,z,h,base,L)

def _bank(b,r,pts,h,z,inside):
    # Shared corners. The inner training wall finishes in a rounded nose,
    # leaving the remaining reach open where both bodies of water join.
    for i,(A,B) in enumerate(zip(pts,pts[1:])):
        v=Vector(B)-Vector(A);length=v.length;v.normalize()
        b.beam(conc,(*A,h-8),(*B,h-8),3.15,16)
        r.beam(light,(*A,h),(*B,h),3.25,.17)
        r.beam(wet,(*A,z-.24),(*B,z-.24),3.22,1.62)
        rails(r,A,B,h+.085,paint=steel)
        n=max(1,round(length/10))
        for j in range(n):
            a=Vector(A)+v*length*(j+.5)/n
            r.box(joint,(*a,(z-1+h+.101)*.5),(.091,3.22,h+.101-z+1),atan2(v.y,v.x))
        if i:
            b.tube(conc,(*A,h-16),(*A,h),1.584,16)
            r.tube(light,(*A,h),(*A,h+.087),1.638,16)
    if inside:
        B=pts[-1]
        b.tube(conc,(*B,h-16),(*B,h),1.58,24)
        r.tube(light,(*B,h),(*B,h+.091),1.64,24)
        r.tube(steel,(*B,h+.09),(*B,h+.36),.61,12)
        r.tube(zinc,(*B,h+.35),(*B,h+3.42),.10,10)
        r.box(dark,(*B,h+3.19),(.25,1.10,.88))
        for off in (-.125,.125):
            r.box(gold,(B[0]+off,B[1],h+3.19),(.035,.93,.15))

def spill():
    path=CIV+'/三孔泄水闸'
    b=batch(path,'闸墩 · 3 × 8 m',.062)
    a=batch(path,'门槽、闸门与卷扬设施',.031)
    r=batch(path,'检修桥与拦污栅')
    t=batch(path,'泄水渠 · 护坦与消力池')
    g=batch(path,'检修栈桥 · 远控信号与启闭设备')
    w=batch(WATER,'泄水渠道')
    x=-180
    b.block(deep,x-17.5,x+17.5,173,208,22,48)
    for y,dy in [(174.5,3),(185.25,2.5),(195.75,2.5),(206.5,3)]:
        b.box(light,(x,y,60.15),(35,dy,24.30))
        b.box(conc,(x,y,72.90),(35,dy,1.20))
        b.tube(conc,(x-17.5,y,48),(x-17.5,y,71.4),dy*.5,18)
        b.tube(wet,(x-17.5,y,61.44),(x-17.5,y,62.85),dy*.5+.03,18)
        for s in (-1,1):
            for u in (-191,-180,-168):
                a.box(strut,(u,y+s*(dy/2+.02),59.86),(.49,.13,23.72))
                r.box(steel,(u+.07,y+s*(dy/2+.09),59.86),(.12,.14,23.72))
            rails(r,(-173,y+s*(dy*.5-.18)),(-164.15,y+s*(dy*.5-.18)),73.5,paint=steel)
    for y in (180,190.5,201):
        a.box(steel,(x,y,56.3),(2,8,16.6))
        for j in range(10):
            a.box(strut,(x+1.32,y,48.8+j*1.62),(.8,8,.25))
            a.box(grille,(x+1.73,y,48.8+j*1.62),(.09,8,.37))
        for k in (-1,1):
            v=y+k*2.68
            a.box(grille,(x+1,v,56.5),(1.67,.24,16.7))
            a.tube(zinc,(x,v,64),(x,v,72.4),.12)
            a.beam(grille,(x+1.81,y+k*3.81,48.7),(x+1.81,y-k*3.81,63.9),.113,.21)
        for j in range(-13,14):r.box(steel,(-191.12,y+j*.28,56.5),(.21,.067,17))
        for h in (50,54,58,62,64.8):r.box(grille,(-191.26,y,h),(.13,7.98,.154))
    b.block(light,-183,-173,173,208,72.30,73.50)
    for u in (-173.55,):
        rails(r,(u,173),(u,208),73.50,paint=steel)
    # The red machine seen in the November aerial is a compact travelling
    # portal, NOT a red beam spanning all three bays. Rails run across the bays.
    base=73.50
    b.block(conc,-195.9,-182.99,173,208,72.30,base-.06)
    b.block(tarmac,-195.88,-183.01,173,208,base-.06,base+.012)
    for y in (180.,190.5,201.):
        for x0 in (-191.,-180.):
            g.box(grille,(x0,y,base+.024),(1.9,7.92,.03))
            for k in range(16):
                g.box(zinc,(x0,y-3.72+k*.493,base+.044),(1.86,.057,.028))
    # Remove conflicting transverse handrails on the rail bed. Deck edge
    # protection is carried by the upstream service curb and downstream edge.
    cx,cy=-185.5,201.
    q=batch(path,'单孔移动门机 · 台车、卷扬机房和检修护栏',.025)
    for side in (-1,1):
        u=cx+4.34*side
        q.box(deep,(u,190.5,base+.084),(.56,34.72,.168))
        q.box(steel,(u,190.5,base+.211),(.118,34.73,.135))
        q.box(zinc,(u,190.5,base+.293),(.183,34.73,.049))
        for e in (-1,1):
            v=cy+e*2.52
            for dy in (-.515,.515):
                q.tube(dark,(u-.258,v+dy,base+.68),(u+.258,v+dy,base+.68),.37,16)
            q.box(ruby,(u,v,base+1.03),(.85,2.38,.72))
            q.beam(red,(u,v,base+1.29),(cx+4.13*side,cy+e*2.52,base+7.51),.68,.72)
            q.beam(ruby,(u,v,base+6.15),(cx+4.13*side,cy+e*1.77,base+7.23),.475,.507)
            q.beam(ruby,(u,v,base+6.05),(cx+3.24*side,cy+e*2.52,base+7.36),.521,.491)
        q.box(red,(u,cy,base+1.31),(.79,7.41,.76))
        q.box(red,(cx+4.10*side,cy,base+7.64),(.92,7.74,1.06))
        q.box(red,(cx,cy+3.52*side,base+7.59),(8.66,.82,1.03))
    q.box(ruby,(cx,cy,base+8.29),(9.54,7.98,.43))
    q.box(red,(cx,cy,base+10.24),(7.55,6.84,3.5))
    q.box(ruby,(cx,cy,base+12.09),(7.98,7.31,.27))
    for side in (-1,1):
        for j in (-1.5,-.5,.5,1.5):
            q.box(ivory,(cx+side*3.788,cy+1.67*j,base+9.94),(.069,.857,.954))
            q.box(glass,(cx+side*3.832,cy+1.67*j,base+9.94),(.043,.734,.837))
            q.box(zinc,(cx+side*3.863,cy+1.67*j,base+9.94),(.028,.034,.821))
        for j in (-1,0,1):
            q.box(ivory,(cx+2.28*j,cy+side*3.456,base+9.88),(1.076,.079,1.037))
            q.box(glass,(cx+2.28*j,cy+side*3.518,base+9.88),(.968,.062,.941))
            q.box(zinc,(cx+2.28*j,cy+side*3.558,base+9.88),(.036,.037,.922))
        for u in (cx-2.1,cx+2.1):
            q.tube(dark,(u,cy+side*1.8,base+.15),(u,cy+side*1.8,base+7.98),.035,8)
        rails(q,(cx+side*4.67,cy-3.89),(cx+side*4.67,cy+3.89),base+8.51,paint=gold,pitch=1.25)
        rails(q,(cx-4.67,cy+side*3.89),(cx+4.67,cy+side*3.89),base+8.51,paint=gold,pitch=1.25)
    # The small light-coloured room stands off the travel path, on the bank.
    q.box(ivory,(-172.8,213.65,75.8),(7.2,6.6,4.6))
    q.box(light,(-172.8,213.65,78.23),(7.86,7.24,.26))
    for j in (-1,0,1):
        q.box(window,(-169.14,213.65+2.03*j,76.13),(.133,1.47,1.66))
    q.box(steel,(-172.81,210.29,74.91),(1.85,.16,2.82))
    rails(r,(-195.78,173),(-195.78,208),base,paint=steel)
    for i in range(3):
        y=180+10.5*i
        for j in range(12):
            g.box(gold if j%2 else steel,(-173.29,y-3.63+j*.66,73.575),(.29,.664,.15))
        g.box(steel,(-173.35,y,74.66),(.33,1.61,.58))
        for j in (-1,1):
            g.tube(red if j==1 else dark,(-173.21,y+j*.32,74.66),(-173.12,y+j*.32,74.66),.18,12)
    w.block(aqua,-198,-180,173,208,48,UP)
    up=[(-198,173)]+upper_island()+[(-540,98),(-440,131),(-360,147),(-258,194),(-198,208)]
    w.xy(aqua,up,UP-8,UP)
    b.xy(floor,up,UP-10,UP-8)
    _bank(b,r,[(-198,173),(-224,173),(-227,172),(-229,169.8),(-230,166.5),(-230,164.)],66.8,UP,False)
    _bank(b,r,[(-198,208),(-210,205.2),(-215,203.7),(-218,202.1),(-220,199.8)],66.8,UP,False)
    _bank(b,r,up[-5:],UP+.38,UP,False)
    for a,c in zip(upper_island(),upper_island()[1:]):
        b.beam(conc,(*a,55.2),(*c,55.2),1.,15.)
    tailwater.apron()
    tailwater.drop()
    b.block(conc,-163,217,173,208,18,23)
    for y,s in ((173,1),(208,-1)):
        b.box(conc,(27,y,40.1),(380,3,43.6))
        b.box(light,(27,y,62.03),(380,3.15,.27))
        rails(r,(-161,y),(217,y),62.165,paint=steel)
        # Expansion joints meet the actual inner face rather than floating
        # half a metre in front of the retaining wall.
        v=y+1.51*s
        for u in range(-151,217,12):
            t.box(joint,(u,v,46),(.092,.073,31.8))
            t.box(joint,(u,y,62.177),(.085,3.12,.024))
        # Oxide tide lines and a narrow scalloped damp strip. The concrete
        # between marks is continuous over the 380 m reach.
        ox=bpy.data.materials.get('渠壁 · 含铁渗痕') or mat('渠壁 · 含铁渗痕','c6aa81',.85,0,.43,.025,'775843')
        t.box(wet,(27,v,52.46),(369,.082,1.69))
        t.box(ox,(27,v,53.633),(369,.072,.488))
        t.box(ox,(27,v,54.177),(369,.057,.147))
        for i in range(128):
            h=1.06+.421*sin(i*.37)+.183*cos(i*1.46)
            t.box(wet,(-156.61+i*2.88,v+s*.029,52.29+h*.5),(2.887,.029,h))
        for h in (38.5,43.5,48.5,53.5,58.5):
            t.box(deep,(27,v,h),(379,.06,.076))
        for u in (-48,40,128):
            for j in (-1,1):t.box(zinc,(u+j*.34,v+s*.24,47.1),(.079,.072,30))
            for j in range(87):t.box(zinc,(u,v+s*.24,32.44+j*.34),(.73,.07,.07))
            for j in range(10):t.box(steel,(u,v+s*.12,33+j*3.1),(.78,.3,.09))
            lamp(r,u+3,y,62.16,s,6.3)
    # Chamber side spill channel uses its own sill and a raised pool. See Fig.3.
    # Fig.3 labels the stilling reach, apron and intermediate channel at
    # 48.00 / 50.50 / 46.50. The November aerial shows water held upstream
    # of the terminal drop. The displayed stage and crest profile are inferred.
    t=batch(path,'消力池、护坦、海漫、中间渠道与末端跌水')
    t.xz(pavement,[(-163,22),(-163,48),(-112,48),(-109,50.5),
        (-82,50.5),(-68,46.5),(212,46.5),(212,22)],174.5,206.5)
    w.xz(aqua,[(-163,52.2),(-163,48),(-112,48),(-109,50.5),
        (-82,50.5),(-68,46.5),(212,46.5),(212,52.2)],174.5,206.5)
    for j in range(7):
        t.box(light,(-116,177+4.4*j,48.67),(4,1.82,1.36))
    b.block(conc,-210,-197,86,173,38,66.75)
    b.block(conc,-197,-163,168.95,173,29,73.5)
    b.block(conc,-195,-161,208,217.5,21,73.5)
    # Access road inner edge is y=219.19 m. Leave room for the shoulder.
    rails(r,(-191.82,217.31),(-161.5,217.31),73.5,paint=steel)
    for j in range(6):
        g.box(joint,(-192+j*5.92,217.505,69.25),(.072,.033,8.3))
    b.block(conc,-160,196,171.9,173,21,53.55)
    for x0 in (-192,-166):
        for u,v in [(169,172.7),(208.3,217.3)]:rails(r,(x0,u),(x0,v),73.5,paint=steel)
    # At the 73.50 m crest the gatehouse, roadway and hoist share a level
    # landing; no intervening stair flight is shown in the bridge photograph.
    from sluice_detail import crest
    crest(path,base,cx,cy)
    # The downstream face of the three gate bays. Each has one distinct
    # inclined hood above a recessed opening. Photo 9 is seen from +Y.
    b=batch(path,'泄水闸背面 · 三孔斜罩、检修缝与墩鼻',.04)
    for y in (174.5,185.25,195.75,206.5):
        w=1.25 if y in (185.25,195.75) else 1.5
        b.xz(conc,[(-163.5,61.53),(-163.5,73.50),(-161.24,73.50),
                   (-161.24,68.0),(-162.25,64.55)],y-w,y+w)
        b.box(light,(-161.561,y,73.39),(.702,2*w+.034,.25))
        for z in (66.,69.8,72.6):
            b.box(deep,(-161.242,y,z),(.04,2*w+.025,.037))
    for y in (180.,190.5,201.):
        b.block(deep,-170.42,-162.39,y-3.99,y+3.99,68.0,73.49)
        b.block(black,-162.51,-162.28,y-3.055,y+3.055,68.27,72.63)
        b.xz(conc,[(-163.56,72.95),(-161.82,72.37),(-157.56,67.31),
                   (-159.79,65.281),(-163.56,69.55)],y-2.73,y+2.73)
        for k in (-1,1):
            u=y+2.79*k
            b.beam(steel,(-162.67,u,72.10),(-159.85,u,68.70),.234,.379)
            b.tube(ruby,(-162.248,u,71.61),(-160.91,u,69.98),.223,12)
            b.tube(zinc,(-160.91,u,69.98),(-159.817,u,68.63),.13,10)
            b.tube(ruby,(-159.905,u-.189,68.714),(-159.905,u+.189,68.714),.306,12)
        b.box(light,(-162.965,y,73.332),(1.91,7.966,.364))

    for y in (175.05,206.06):
        b.box(conc,(-161.3,y,56.8),(3.443,1.255,11.6))
