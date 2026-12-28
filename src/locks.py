from palette import *
from lock_parts import conduits, gate_detail, chamber_face, operating_gear, frame_heights

BODY='01 双线船闸'
POOLS='02 三级省水池'
MITRE='03 人字门与液压机构'
WATER='08 各分区水面'
UP,DN=62.1,35.0
LEVEL={1:59.4,-1:38.2}
LANE={1:'一线 · 左岸',-1:'二线 · 右岸'}
# 广西日报 2026-03-20 一版给出地下圆柱直径 1.50 m、高 8.30 m，
# 并报道全枢纽省水池共 1302 根。纵向分列、细分数量无竣工图，按本模型估配。
# 图 2 横断面可辨七排。下层靠闸室侧的内墙与上方挑檐对齐，
# 从图中同一比例换算至 |Y| ≈ 62 m。墙脚倒角及柱帽放大尺寸亦为图估。
def _low_vault(path,s,L,sec):
    wall=batch(path,'Ⅲ · 地下池侧墙与腋角',.045)
    a=L if sec else L-3
    def edge(vertices):
        wall.yz(conc,[(s*y,h) for y,h in vertices],-a,a)
    edge([(60,38.55),(63,38.55),(62,39.55),(62,45.85),(63,46.85),(60,46.85)])
    edge([(110.5,38.55),(114.5,38.55),(114.5,46.85),(110.5,46.85),
          (111.5,45.85),(111.5,39.55)])
    if not sec:
        for x0,x1 in ((-L,-a),(a,L)):
            wall.block(conc,x0,x1,s*60,s*114.5,38.55,46.85)
    # One closed mesh island per column, with integral flared ends.
    col=batch(path,'Ⅲ · 地下池圆柱 · 柱网估配')
    rings=((38.55,1.05),(39.05,.75),(46.35,.75),(46.85,1.05))
    n=16
    circle=[(cos(2*pi*j/n),sin(2*pi*j/n)) for j in range(n)]
    faces=[tuple(reversed(range(n))),tuple(range(3*n,4*n))]
    for k in range(3):
        for j in range(n):
            i=k*n+j
            q=k*n+(j+1)%n
            faces.append((i,q,q+n,i+n))
    # Section and main scene use one lattice, cropped at the section ends.
    for i in range(-39,40):
        x=3.5*i
        if abs(x)+1.05>=a:
            continue
        for row in range(7):
            y=s*(65.+6.75*row)
            col.add(conc,[(x+r*dx,y+r*dy,h) for h,r in rings for dx,dy in circle],faces)
    assert len(col.v)==(63 if sec else 553)*4*n
    if not sec:
        scene['省水池立柱 · 示意估配']=(
            '广西日报 2026-03-20 报道总数 1302 根、地下圆柱直径 1.5 m、高 8.3 m。'
            '模型分配为两岸地下各 7 排 × 79 列，共 1106 根，另有池内矩形柱 132 根和阀站圆柱 64 根。'
            '分项数量、3.5 m 纵距及柱位为示意估配。栈桥、楼梯等附属支撑另计。')


def section_body(sec=False):
    """Shared sections of two full chambers and a separate short physical section."""
    L=17 if sec else 141
    P='断面 · 闸室及输水廊道' if sec else BODY
    Q='断面 · 三级省水池' if sec else POOLS
    W='断面 · 水体' if sec else WATER
    B=batch(P,'中墩 · 40 m',.07)
    for s in ([1] if sec else [1,-1]):
        lane=LANE[s];path=P+'/'+lane
        conduits(P,path,L,s,B,sec,None if sec else LEVEL[s])
        # Separate upper basin and supporting vault. z levels follow fig. 2
        pq=Q+'/'+('左岸池组' if s==1 else '右岸池组')
        _low_vault(pq,s,L,sec)
        top=batch(pq,'Ⅰ · 组合池与顶板 1.80 m',.065)
        top.block(conc,-L,L,s*60,s*114.5,46.85,48.65)
        top.block(conc,-L,L,s*111.5,s*114.5,48.65,58.25)
        top.block(light,-L,L,s*111.35,s*114.65,58.25,58.48)
        outer=batch(pq,'Ⅱ · 独立池与岸坡 1∶1.5',.07)
        lo,hi=(-L,L) if sec else (-187,193)
        outer.yz(conc,[(s*y,z) for y,z in [(114.5,33.7),(172,33.7),(172,52.6),(169,52.6),(155.5,43.6),(114.5,43.6)]],lo,hi)
        outer.block(light,lo,hi,s*169,s*172,52.6,52.8)
        if not sec:
            for a,c in [(-187,-183),(189,193)]:
                outer.block(conc,a,c,s*114.5,s*169,43.6,52.6)
            for a,c in [(-141,-138),(138,141)]:
                top.block(conc,a,c,s*60,s*111.5,48.65,58.25)
            for x in range(-180,190,10):
                outer.beam(deep,(x,s*155.5,43.6),(x,s*169,52.65),.115,.065)
            rr=batch(pq,'池边栏杆及伸缩缝')
            for k,h in [(112,58.48),(170.6,52.8)]:rails(rr,(lo if k>150 else -141,s*k),(hi if k>150 else 141,s*k),h,paint=steel)
            for x in range(-136,141,8):
                rr.block(deep,x-.046,x+.046,s*111.4,s*114.6,58.48,58.49)
        # Model solids for the section. In the full scene only the water surfaces are shown.
        for name,a,c,z0,z in [('Ⅰ',60,111.5,48.65,55.8 if s<0 else 51.1),('Ⅲ',62,111.5,38.55,45 if s<0 else 40),('Ⅱ',114.5,155.5,43.6,50.6 if s<0 else 47.4)]:
            w=batch(W,'省水池 '+name+' · '+lane)
            aa,bb=(lo+4,hi-4) if name=='Ⅱ' else (-L+3,L-3)
            if sec:aa,bb=-L,L
            if name=='Ⅱ':
                w.yz(cutwater if sec else pool,[(s*a,z0),(s*c,z0),(s*(c+(z-z0)*1.5),z),(s*a,z)],aa,bb)
            elif name=='Ⅲ':
                w.yz(cutwater if sec else pool,
                     [(s*(a+1),z0),(s*(c-1),z0),(s*c,z0+1),(s*c,z),(s*a,z),(s*a,z0+1)],aa,bb)
            else:w.block(cutwater if sec else pool,aa,bb,s*a,s*c,z0,z)
        if sec:
            batch(W,'闸室水体 · '+lane).yz(cutwater,[(20,26.8),(21,25),(25.42,25),(25.42,26),(31.58,26),(31.58,25),(42.42,25),(42.42,26),(48.58,26),(48.58,25),(53,25),(54,26.8),(54,LEVEL[s]),(20,LEVEL[s])],-L,L)
            continue
        deck=batch(path,'临水防护及照明')
        for k,sign in [(20,1),(54,-1)]:
            y=k*s;t=s*sign
            chamber_face(path,y,t,LEVEL[s],L)
            rails(deck,(-140.5,y-t*.26),(140.5,y-t*.26),66.97,paint=steel,pitch=2)
            for x in range(-126,129,28):lamp(deck,x,y-t*1.92,66.8,t,9.6)
        for y in [13,61]:
            deck.box(deep,(-4,s*y,66.86),(398,1.14,.125))
            deck.box(steel,(-4,s*y,66.98),(398,.22,.16))
            for x in range(-201,194,2):deck.box(strut,(x,s*y,66.94),(.13,.68,.075))
        for y in [17,57]:
            deck.box(pavement,(-4,s*y,66.82),(398,3.65,.043))
            stripe(deck,(-199,s*(y-1.66)),(193,s*(y-1.66)),66.853,.12,398,1,gold)

def gate(s,up):
    y=37*s; x=-164 if up else 176
    tip=x-7.5; z0=49.8 if up else 26.; z1=65.08
    lab=('上闸首 · ' if up else '下闸首 · ')+LANE[s]
    for t in [-1,1]:
        path=MITRE+'/'+lab
        b=batch(path,'人字门叶 · '+('左' if t==1 else '右'),.042)
        f=batch(path,'加劲肋与背拉杆 · '+str(t),.024)
        m=batch(path,'闸顶走道及启闭臂 · '+str(t))
        p=Vector((x,y+t*17.35,0));d=Vector((tip,y,0))-p;L=d.length;d.normalize()
        a=Vector((abs(d.y),t*d.x,0)); # downstream-facing perpendicular
        def pt(u,v,h):
            # Mitered meeting edge. Both leaves terminate at the lock axis,
            # including the offset upstream skin and downstream flanges.
            return p+d*(u-v*a.y/d.y*max(0.,(u-L+3.4)/3.4))+a*v+Z*h
        def plate(group,mat,u0,u1,v0,v1,h0,h1):
            corners=[pt(u,v,0).xy for u,v in [(u0,v0),(u1,v0),(u1,v1),(u0,v1)]]
            group.xy(mat,corners,h0,h1)
        plate(b,steel,0,L-.019,-1.125,-.795,z0,z1)
        plate(b,dark,L-.19,L,-1.147,1.18,z0,z1)
        plate(b,strut,L-.29,L-.058,-.82,1.15,z0,z1)
        plate(b,grille,L-.37,L-.025,1.15,1.238,z0,z1)
        for level in range(int((z1-z0)/.91)):
            h=z0+.39+.91*level
            m.tube(steel,pt(L-.176,1.209,h),pt(L-.176,1.27,h),.082,8)
            m.tube(zinc,pt(L-.176,1.27,h),pt(L-.176,1.327,h),.059,6)
        if not up:
            # Paired runs near the meeting joint, visible looking downstream from
            # the chamber. Pitch and standoffs are interpreted from the photo.
            face=batch(path,'迎水面扶梯与面板分缝 · '+str(t))
            for u in (L-.41,L-1.09):
                face.tube(zinc,pt(u,-1.355,z0+.44),pt(u,-1.355,66.73),.048,10)
                for i in range(19):
                    h=z0+.68+2.13*i
                    face.tube(grille,pt(u,-1.375,h),pt(u,-1.104,h),.052,8)
            for i in range(123):
                h=z0+.56+.326*i
                face.tube(zinc,pt(L-1.105,-1.357,h),pt(L-.395,-1.357,h),.035,8)
            for i in range(1,10):
                h=z0+i*(z1-z0)/10
                face.beam(strut,pt(.06,-1.13,h),pt(L-.21,-1.13,h),.023,.032)
            for i in (1,2,3):
                u=L*i/4
                face.tube(strut,pt(u,-1.125,z0+.04),pt(u,-1.125,z1-.04),.014,6)
        heights=frame_heights(z0,z1)
        bays=(0,.066,.147,.32,.5,.68,.853,.934,1)
        gate_detail(path,t,pt,L,z0,z1,heights,bays)
        operating_gear(path,t,pt,L,z0,z1,heights,bays,y,x)
        for j,z in enumerate(heights):
            plate(f,strut,0,L-.13,-.795,.895,z-.085,z+.085)
            # Narrow flanges over the main field, deeper bottom girders.
            thick=.17 if not up or j<4 or j==12 else .102
            plate(f,grille,0,L-.13,.87,1.03,z-thick,z+thick)
        for frac in bays[:-1]:
            u=.16+(L-.32)*frac
            f.beam(strut,pt(u,-.89,(z0+z1)/2),pt(u,1.01,(z0+z1)/2),.19,z1-z0)
            f.beam(grille,pt(u-.15,1.015,(z0+z1)/2),pt(u+.15,1.015,(z0+z1)/2),.14,z1-z0)
        for j in (() if up else (-1,0,1)):
            for k in range(2):
                cuts=[z0+.7,z0+19.54,z1-.8]
                for l in [0,1]:
                    v=1.24+l*.176
                    f.beam(grille,pt(1.45+.33*j,v,cuts[k+l]),pt(L-1.45+.33*j,v,cuts[k+1-l]),.18,.16)
        b.tube(steel,pt(0,0,z0-.6),pt(0,0,66.91),.63,18)
        b.tube(zinc,pt(0,0,66.9),pt(0,0,67.13),.74,18)
        plate(m,grille,0,L-.02,-.95,.95,66.505,66.695)
        # cylinder, polished rod, walking deck and trunnion
        A=Vector((x+6,y+t*21,67.43));B=pt(2.6,.2,67.43)
        m.tube(red,A,A.lerp(B,.56),.48,16)
        m.tube(mirror,A.lerp(B,.56),B,.255,14)
        for a1 in [.02,.53]:m.tube(ruby,A.lerp(B,a1),A.lerp(B,a1+.04),.57,16)
        for v in [A,B]:
            m.tube(steel,v-Z*.69,v+Z*.69,.41,14);m.tube(gold,v+Z*.69,v+Z*.76,.37)
        m.beam(steel,pt(0,0,66.5),B,.78,1.5)
        # Clevises on both trunnions, supply/return lines, gland and end cap.
        n=Vector((B.y-A.y,A.x-B.x,0)).normalized()
        for w in (-.34,.34):
            m.tube(steel,A+n*w+Z*.28,A.lerp(B,.52)+n*w+Z*.28,.042,8)
        for j in range(12):
            w=n*(.515*cos(j*pi/6))+Z*(.515*sin(j*pi/6))
            m.tube(zinc,A.lerp(B,.552)+w,A.lerp(B,.578)+w,.042,6)
        for v in (A,B):
            for dz in (-.43,.43):
                m.tube(strut,v+Z*dz,v+Z*(dz+.12),.65,16)
        m.tube(steel,A-Z*1.04,A-Z*.63,.86,16)
        # Coated jambs and stripes on the downstream side of the hinge.
        edge=y+t*17
        # Break the jamb plating into independent, recessed-joint panels.
        m.block(steel,x-1,x+12.7,edge,edge-t*.015,z0-.8,66.78)
        for j in range(6):
            u=x-1+j*13.7/6
            m.block(grille,u+.013,u+13.7/6-.013,edge-t*.015,edge-t*.024,z0-.78,66.78)
        for j in range(6):
            u=x+.12+2.4*j
            for h0 in range(1,int(z1-z0),3):
                m.tube(strut,(u,edge-t*.024,z0+h0),(u,edge-t*.05,z0+h0),.047,8)
        # Flat staff with alternating red E marks. Fourteen mirrored pairs
        # are visible in the upstream photo. No assumed numeric readings.
        h=x+4
        hh=y+t*16.952
        bottom=z0+.08
        top=z1-4.26 if up else z1
        m.box(ivory,(h,hh,(bottom+top)/2),(.56,.052,top-bottom))
        marks=28 if up else 2*int(z1-z0)
        pitch=(top-bottom-.32)/marks
        for j in range(marks):
            sign=1 if j%2 else -1
            elevation=bottom+.02+pitch*j
            m.box(ruby,(h+sign*.19,hh-t*.03,elevation+.5*pitch),(.096,.009,.94*pitch))
            for l in (1,5,9):
                m.box(ruby,(h+sign*.079,hh-t*.03,elevation+.1*l*pitch),(.126,.009,.169*pitch))
        m.box(black,(x+8.5,y+t*16.87,64.2),(.75,.32,1.78))
        m.tube(signal,(x+8.5,y+t*16.66,64.56),(x+8.5,y+t*16.51,64.56),.26,16)
    if up:
        batch(BODY,'上游门槛').block(conc,-204,-163.9,y-17,y+17,24.99,49.8)
    else:
        batch(BODY,'下游门槛').block(conc,162,196,y-17,y+17,24.99,26)

def ends():
    for up in [True,False]:
        a,b=(-204,-141) if up else (141,196)
        path=BODY+('/上闸首 63 m' if up else '/下闸首 55 m')
        h=batch(path,'闸首中墩与边墩',.12)
        h.block(conc,a,b,-20,20,9,66.8)
        surf=batch(path,'闸首 · 深灰铺装')
        surf.block(deck_finish,a+.32,b-.32,-19.23,19.23,66.77,66.819)
        for s in [1,-1]:
            y=37*s
            from gallery import recess
            recess(h,path,a,b,s,up)
            surf.block(deck_finish,-186.9 if up else a+.32,b-.32,s*54.69,s*113.8,66.77,66.819)
            h.block(conc,a,b,s*20,s*54,10,25)
            if up:
                h.block(light,-202,-187,s*65,s*171.9,38,73.5)
            else:
                h.block(deep,193,196,s*114.5,s*172,22,53.6)
            gate(s,up)
            for u in [-20,-54]:
                w=batch(path,'护角与墩面')
                for k in range(5):
                    w.block(deep,a+4+k*9,a+4.11+k*9,-s*u,-s*u+s*.047,34,66.8)
            # End each water volume in the middle of the steel skin, upstream
            # of the open ribs. Hinge line at 17.35 m, wall face at 17.00 m.
            offset=-.96*math.hypot(17.35,7.5)/17.35
            def edge(hinge):return hinge+offset-.35*7.5/17.35
            def apex(hinge):return hinge+offset-7.5
            ah,at,bh,bt=edge(-164.),apex(-164.),edge(176.),apex(176.)
            for nm,co,z in [('上游', [(-204,-17),(ah,-17),(at,0),(ah,17),(-204,17)],UP),
                             ('下游',[(bh,-17),(196,-17),(196,17),(bh,17),(bt,0)],DN)]:
                if (nm=='上游')==up:
                    batch(WATER,'闸首水面 · '+nm).xy(aqua,[(x,y+v) for x,v in co],z-.24,z)
            if up:
                w=batch(WATER,'闸室 · '+LANE[s])
                w.xy(aqua,[(x,y+v) for x,v in [(ah,-17),(bh,-17),(bt,0),(bh,17),(ah,17),(at,0)]],LEVEL[s]-.24,LEVEL[s])

