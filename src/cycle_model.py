"""一线水工透视模型。米，闸室中点为 x=0，上游在 -X，左岸在 +Y。
按水力特征断面建模。廊道按净空内壁建开放式切口，井位及渐变段见考证说明。
Pure geometry shared between Blender and the film renderer, no file I/O on import.
"""
from math import sin,cos,pi,atan2,hypot,sqrt
from pathlib import Path
from functools import lru_cache
import numpy as np
import cycle_state as cs
R=Path(__file__).resolve().parents[1]
ICE='CEDCE2'; CON='9DB0BC'; SHALE='526D80'; EDGE='D9E6EB'; INK='264458'
MET='42728B'; BRASS='F1B75D'; RED='DC653D'; SEA='279BAE'; SKIN='307883'
MINT='78F4D4'; YELL='FFCB63'
TINT=['76CBEA','5AC3D9','629CE0','7E84D0','ECA560','54BCB6']
GROUPS=['00 · 闸室及水工边界','01 · 上游侧向进水','02 · 中墩主廊道及立体分流','03 · 四区段闸底配水','04 · 一级池','05 · 二级池','06 · 三级池','07 · 下游顶出水','08 · 工作阀与检修构件','09 · 船舶与人字门','10 · 流向标记','11 · 剖视轮廓']
ALL=(0,1,2,3)
# 0 exterior, 1 opened structure, 2 detailed floor, 3 valves
OUT=(0,);SUB=(1,2,3);PHASES='闸一二三下上'
HEX=lambda c:tuple(bytes.fromhex(c)) if isinstance(c,str) else tuple(c)
FACES=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
class Part:
    def __init__(self,g,name,views=ALL,motion='',meta=''):
        self.g=g;self.name=name;self.views=views;self.motion=motion;self.meta=meta
        self.v=[];self.f=[];self.c=[]
    def add(self,v,f,c):
        off=len(self.v); self.v.extend(v)
        for face in f:
            self.f.append(tuple(off+i for i in face));self.c.append(HEX(c))
    def box(self,c,x0,x1,y0,y1,z0,z1):
        a,b=sorted((x0,x1));l,r=sorted((y0,y1));h,k=sorted((z0,z1))
        if min(b-a,r-l,k-h)<1e-6:return
        self.add([(i,j,z) for z in (h,k) for i,j in ((a,l),(b,l),(b,r),(a,r))],FACES,c)
    def bar(self,c,a,b,w,h=None,n=4):
        a,b=np.array(a,float),np.array(b,float)
        d=b-a;d/=np.linalg.norm(d)
        u=np.cross((0,0,1),d) if abs(d[2])<.999 else np.cross((0,1,0),d)
        u/=np.linalg.norm(u);v=np.cross(d,u)
        if n==4:
            ring=[u*(i*w*.5)+v*(j*(h or w)*.5) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
        else:
            ring=[(u*cos(i*2*pi/n)+v*sin(i*2*pi/n))*(w*.5) for i in range(n)]
        self.add([tuple(p+r) for p in (a,b) for r in ring],[tuple(reversed(range(n))),tuple(range(n,n*2))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],c)
    def tube(self,c,x,y,z0,z1,w,n=12):
        self.bar(c,(x,y,z0),(x,y,z1),w,None,n)
    def rect(self,c,x0,x1,y0,y1,z,w=.16):
        for y in (y0,y1):self.box(c,x0,x1,y-w/2,y+w/2,z-w/2,z+w/2)
        for x in (x0,x1):self.box(c,x-w/2,x+w/2,y0,y1,z-w/2,z+w/2)
    def beam(self,c,x,y,z,dx,dy,dz):
        self.box(c,x-dx*.5,x+dx*.5,y-dy*.5,y+dy*.5,z-dz*.5,z+dz*.5)
    def lines(self,c,path,r):
        for a,b in zip(path,path[1:]):self.bar(c,a,b,r)
    def triangles(self):
        f=[];colors=[]
        for face,c in zip(self.f,self.c):
            for i in range(1,len(face)-1):
                f.append((face[0],face[i],face[i+1]));colors.append(c)
        return np.array(self.v,'f4'),np.array(f,'i4'),np.array(colors,'u1')

# loft between axis-aligned sections; station format (x,y,invert,clear width,height).
# The invert, chamfer and side walls bound an open channel, the roof is cut away.
def ring(pt,axis,offset=0.,corner=.0):
    x,y,z,w,h=pt;r=w*.5+offset;b=z-offset; t=z+h+offset
    cut=max(.001,corner+offset*.57)
    outline=[(-r+cut,b),(r-cut,b),(r,b+cut),(r,t-cut),(r-cut,t),(-r+cut,t),(-r,t-cut),(-r,b+cut)]
    return [(x,y+i,j) if axis==0 else (x+i,y,j) for i,j in outline]
def loft(part,c,a,b,side=True):
    n=len(a)
    part.add(a+b,[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],c)
    if side:part.add(a+b,[tuple(range(n-1,-1,-1)),tuple(range(n,n*2))],c)
def duct(p,axis,rows,c=MET,corner=.0,th=.46,omit=()):
    for l,(a,b) in enumerate(zip(rows,rows[1:])):
        ai,bi=ring(a,axis,0,corner),ring(b,axis,0,corner)
        ao,bo=ring(a,axis,th,corner),ring(b,axis,th,corner)
        # physical lining. Remove entire crown face to see the controlled section.
        for i in (0,1,2,3,5,6,7):
            if (l,i) in omit:continue
            j=(i+1)%8
            loft(p,c if i!=0 else INK,[ai[i],ai[j],ao[j],ao[i]],[bi[i],bi[j],bo[j],bo[i]])
        for i in (4,5):p.bar(ICE,ai[i],bi[i],.17)
def floor(p,c,x0,x1,y0,y1,z0,z1,holes):
    xs=sorted(set([x0,x1]+[x for u in holes for x in u[:2] if x0<x<x1]))
    for a,b in zip(xs,xs[1:]):
        y=y0
        for l,r,u,v in sorted(holes,key=lambda h:h[2]):
            if l<(a+b)/2<r and v>y and u<y1:
                if u>y:p.box(c,a,b,y,u,z0,z1)
                y=max(y,v)
        if y<y1:p.box(c,a,b,y,y1,z0,z1)

def cover(p,a,y):
    # CCTV handover footage: individual transverse cap with two inset feet.
    p.beam(ICE,a,y,25.85,1.42,6.32,.30)
    for s in [-1,1]:
        p.beam(CON,a+s*.58,y,25.575,.26,6.32,.25)
        for k in (-1,1):
            p.beam(SHALE,a+s*.46,y+k*1.80,25.225,.38,.38,.45)
            p.tube(INK,a+s*.43,y+k*2.63,26,26.035,.103,6)

class Model:
    def __init__(self):
        self.parts=[];self.paths=[];self.ports=[];self.slots=[];self.valves=[]
        self.trunk();self.bed();self.ports_pools();self.heads();self.surface();self.ships()
    def part(self,*args,**kw):
        p=Part(*args,**kw);self.parts.append(p);return p
    def path(self,k,pts,r=1.,pitch=17):
        # Every path is described in the filling direction. Reverse on descent.
        self.paths.append((k,pts,r,pitch))
    def trunk(self):
        p=self.part(2,'主廊道 · 单侧净高 9.50',SUB,meta='表1 第4项，净空宽取名义面积除以高度。倒角参考施工报道。')
        duct(p,0,[(x,9.5,13,9,9.5) for x in [-146,-5,5,146]],MET,.5,.62,[(1,2),(1,3),(1,1)])
        for x in range(-140,141,10):
            if abs(x)<6:continue
            p.beam(ICE,x,9.5,13.055,.21,7.9,.09)
            for y in (4.55,14.45):p.beam(EDGE,x,y,17.6,.26,.26,8.4)
        # Divide the 10 m throat vertically into twin 4.25 m openings.
        p=self.part(2,'垂向分流口 · 双层 10 × 4.25 m',SUB,meta='分流舌、下穿和扩散线形为示意。')
        duct(p,1,[(0,14,13,10,4.25),(0,22,13,10,4.25),(0,25.5,12.15,10,4.25),(0,32,12.15,10,4.25),(0,34,13,10,4.25)],'357C92',.0,.23)
        # One half turns up the longitudinal axis, the other half descends over
        # the underpass before the first row of release ports.
        duct(p,1,[(0,14,17.75,10,4.25),(0,22,17.75,10,4.25),(0,25.5,12.15,10,4.25)],MET,0,.23,[(1,0)])
        p.box(BRASS,-5,5,14,22,17.25,17.75)
        for sign in [-1,1]:
            p.bar(ICE,(5*sign,22,22),(5*sign,25.5,16.40),.26)
        # Sides of the common throat taper before the cross gallery.
        for sign,lev in [(-1,19.82),(1,15.22)]:
            self.path(6,[(0,9.5,lev),(0,21,lev),(sign*2.5,26,15.0),(sign*2.5,36.9,15),(sign*10,37,17.75)],.75,10)
        p.box(INK,-4,4,34,40,12.65,13)
        for q in (-1,1):
            p.box(MET,q*4,q*5,33.85,34,12.65,17)
            p.beam(ICE,q*4.52,33.,17.,.96,2,.15)
        p.beam(MET,0,40.22,17.75,8,.44,9.5)
        p=self.part(2,'纵支廊道 · 6 × 9.50 m',SUB,meta='四分区中心按 282 米结构段等分，非竣工桩号。')
        for s in [-1,1]:
            # Lateral apertures toward three independent feeders on each side.
            stations=[4,8,13,20,25,32,37,67.8,73.2]
            skip=[(i,j) for i in (1,3,5,7) for j in (1,2,3)]+[(7,j) for j in (5,6,7)]
            duct(p,0,[(s*x,37,13,6,9.5) for x in stations],MET,0,.34,skip)
            self.path(0,[(s*9,37,17.5),(s*70.5,37,17.5)],1.12,14)
            for y in (28.5,45.5):
                l,u=sorted((s*67.8,s*73.2))
                lo,hi=sorted([34 if y<37 else 40,y+(-2.5 if y<37 else 2.5)])
                p.box(MET,l,u,lo,hi,16.6,17)
                # Fork at each split. The end of the feeder terminates in an
                # open tee so the two outlet rows meet physical side walls.
                e=1 if y>37 else -1
                p.beam(MET,(l+u)/2,y+e*2.67,19.75,5.4,.34,5.5)
                p.beam(EDGE,(l+u)/2,y+e*2.55,22.51,5.4,.19,.19)
                for aa in (l,u):
                    p.beam(MET,aa,37+e*4.5,19.75,.38,3,5.5)
                self.path(0,[(s*70.5,37,17.5),(s*70.5,y,19.5)],.56,9)
    def bed(self):
        for i in range(4):
            x=-105.75+i*70.5
            p=self.part(3,'分区 %d · 双支廊道 5 × 5.5 m'%(i+1),SUB)
            h=self.part(3,'分区 %d · 支孔实切 2 × 12'%(i+1),(0,2),meta='孔长 5、宽 0.22、中心距 4.5。')
            cap=self.part(3,'分区 %d · 消能盖板与裙梁'%(i+1),OUT,meta='顶高 26.00，裙梁底 25.45。支墩和盖板厚度示意。')
            j=self.part(3,'分区 %d · 支孔轮廓'%(i+1),(1,3))
            for y in [28.5,45.5]:
                feed=(-70.5 if i<2 else 70.5)
                d=1 if x>feed else -1
                duct(p,0,[(a,y,17,5,5.5) for a in [feed+d*2.7,x+d*28]],'518DA1',.12,.34)
                self.path(0,[(feed,y,19.45),(x+d*24,y,19.45)],.79,14)
                xx=[x+(k-5.5)*4.5 for k in range(12)]
                floor(h,CON,x-27,x+27,y-2.5,y+2.5,22.5,25,[(a-.11,a+.11,y-2.5,y+2.5) for a in xx])
                for n,a in enumerate(xx):
                    self.slots.append((a,y))
                    j.rect('96C8D5',a-.11,a+.11,y-2.5,y+2.5,22.57,.075)
                    if n in (2,5,8,11):self.path(0,[(a,y,19.6),(a,y,25.5)],.45,7)
                for a in xx: cover(cap,a,y)
        b=self.part(3,'闸底板 · 25.00 m，支孔带留空',OUT)
        holes=[(a-27,a+27,y-2.5,y+2.5) for a in (-105.75,-35.25,35.25,105.75) for y in (28.5,45.5)]
        floor(b,CON,-141,141,20,54,22.5,25,holes)
        # One further cutaway through the energy dissipation cover.
        p=self.part(3,'局部剖开 · 消能盖板及 0.45 m 净隙',(2,))
        for y in (28.5,45.5):
            for x in (-105.75,-35.25,35.25,105.75):
                for n in range(12):cover(p,x+(n-5.5)*4.5,y)

    def gatewell(self,x,y,k,along_x=False):
        # Up and down working ducts have one gate per branch; pool links
        # have a duty gate and a raised reserve gate in the same channel.
        h=12.5 if along_x else 13
        self.valves.append((x,y,k))
        p=self.part(8,'阀井 · '+PHASES[k]+' · 导槽与液压缸',SUB,meta='启闭设备和门槽站位拟合。工作与备用按公开报道。')
        m=self.part(8,'工作阀 · '+PHASES[k],SUB,'v'+str(k))
        def box(o,c,a,b,z,l,w,height):
            if along_x:o.beam(c,x+b,y+a,z,w,l,height)
            else:o.beam(c,x+a,y+b,z,l,w,height)
        def tube(o,c,a,b,z1,z2,w):
            o.tube(c,x+b if along_x else x+a,y+a if along_x else y+b,z1,z2,w)
        for off,kind in ([(0,'main')]+([(-4.3,'isolate')] if y<10 else []) if along_x else [(0,'main'),(9.94 if k==2 else 12.42,'reserve'),(4.7,'isolate')]):
            o=m if kind=='main' else p
            col={'main':RED,'reserve':BRASS,'isolate':MET}[kind]
            z=h+(0 if o is m else 7.05)
            for a in (-2.85,2.85):
                box(p,INK,a,off,h+10,.6,1.48,20)
                box(p,EDGE,a,off,h+10,.66,.4,20.25)
                for u in range(4):box(p,SHALE,a,off,h+20+u*8.1,.54,.63,8.2)
            box(p,CON,0,off,66.1,6.68,2.29,1.4)
            box(p,INK,0,off,66.91,5.16,1.64,.22)
            box(o,col,0,off,z+3.25,5.08,.37,6.5)
            for i in range(7):box(o,col,0,off-.34,z+.23+i*1.0,5.14,.37,.22)
            for i in (-1,1):box(o,SHALE,i*2.51,off,z+3.25,.14,.9,6.55)
            tube(o,EDGE,0,off,z+6.5,z+53,.26)
            tube(p,col,0,off,66.85,75.1,.82)
            for zz in (67.38,74.62,75.02):tube(p,INK,0,off,zz,zz+.14,1.09)
    def ports_pools(self):
        # Interior runs start in the central feeder gallery, underpass
        # the outboard row at z < 17, then flare to the station.
        for k,centre,reach,at,dist,cy in [(1,22.5,54.01,66.39,43.,98.),(2,10.5,6.27,118.83,12.,145.),(3,34.5,62.99,66.39,74.,98.)]:
            z=cs.FLOORS[k-1];col=TINT[k]
            for s in (-1,1):
                sign='西' if s<0 else '东'
                p=self.part(3+k,'池 '+str(k)+' · 支路 '+('A' if s<0 else 'B'),SUB,meta='依据表1第12、13项。支路平面走线和上翻段为拟合。')
                x=s*dist; f=s*reach; a=s*centre
                mid=(f+a)*.5 if k==2 else f
                # Assumed lowered invert. Preserve the valve opening beneath the transverse gallery.
                rows=[(a,40,13,5,6.5),(a,42.5,10.1,5,6.5),(a,48.5,10.1,5,6.5),(mid,60,13,5,6.5)]
                if k==2:rows.append((f,94,13,5,6.5))
                rows.extend([(f,at-2,13,5,6.5),(f,at+13.7,13,5,6.5),(x,cy-7,13,5,12),(x,cy+6.75,13,5,12)])
                duct(p,1,rows,col,0,.33)
                self.gatewell(f,at,k)
                # Vertical bellmouth: 5 x 13.5 clear, expands to 19 x 19.5.
                self.ports.append((k,x,cy,z))
                def throat(z,w,h):
                    return [(x+i*w*.5,cy+j*h*.5,z) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
                corners=[(20,5,13.5),(z-9,5,13.5),(z-6,6.9,14.3),(z-3,11.1,16.4),(z,19,19.5)]
                for la,lb in zip(corners,corners[1:]):
                    aa=throat(*la);bb=throat(*lb)
                    for j in (1,2,3):
                        p.add([aa[j],aa[(j+1)%4],bb[(j+1)%4],bb[j]],[(0,1,2,3)],col)
                    for j in (0,1,2,3):p.bar(EDGE,aa[j],bb[j],.28)
                p.rect(EDGE,x-9.5,x+9.5,cy-9.75,cy+9.75,z,.46)
                b=self.part(3+k,'池口 · '+str(k)+' / '+('A' if s<0 else 'B'),OUT)
                b.rect(SHALE,x-9.5,x+9.5,cy-9.75,cy+9.75,z,.4)
                self.path(k,[(x,cy,z+1),(x,cy,22),(x,cy,16.5),(x,cy-7,16.3),(f,at+13.7,16.2),(f,at-2,16.2)]+([(f,94,16.2)] if k==2 else [])+[(mid,60,16.2),(a,48.5,13.35),(a,42.5,13.35),(a,40,16.2),(a,37,16.2)],1.55,14)
    def heads(self):
        for s,k in ((-1,5),(1,4)):
            g=1 if s<0 else 7
            col=TINT[k]
            for j,y in enumerate((4.45,14.55)):
                p=self.part(g,'充水'*(s<0)+'泄水'*(s>0)+'支路 '+str(j+1),SUB,meta='主廊道至双支的渐变位置估配。')
                rows=[(s*146,7.25+j*4.5,13,4.5,9.5),(s*161,y,12.5,5,6.5),(s*185,y,12.5,5,6.5)]
                self.gatewell(s*175,y,k,True)
                if k==5:
                    x=-229+j*12
                    rows.extend([(-193,y,16,6,7),(-207,y,37,8,8),(x+4,y,39,8,8)])
                    duct(p,0,rows,col,.22)
                    p.box(col,x-4.4,x-4,y-4,y+4,39,47)
                    p.box(col,x-4,x+4,y-4.4,y-4,39,47)
                    p.box(INK,x-4,x+4,y-4,y+4,38.6,39)
                    # Pair of 8x8 transverse galleries. Three groups of slot widths.
                    duct(p,1,[(x,y+4,39,8,8),(x,20,39,8,8),(x,54,39,8,8)],col,.18,.49,[(1,n) for n in (5,6,7)])
                    q=20.
                    p.box(SHALE,x-4.62,x-4,q,54,45,47.3)
                    for u in (1.6,1.2,.8):
                        for i in range(6):
                            p.box(CON,x-4.6,x-4,q,q+.65,39,45)
                            q+=u+.65
                    p.box(CON,x-4.6,x-4,q,54,39,45)
                    self.path(k,[(x-6,44,42),(x,44,42),(x,y,42),(-207,y,40),(-193,y,19),(-185,y,15.8),(-161,y,15.8),(-146,7.25+j*4.5,17.7),(-139,9.5,17.7)],1.2,14)
                else:
                    start=209+(1-j)*26
                    rows.extend([(189,y,12.5,6.4,7.4)]+[(start+u,y,12.5,6.4,10) for u in (-3.2,3.2,8.8,15.2)])
                    duct(p,0,rows,col,.22,.35,[(i,jj) for i in (4,6) for jj in (1,2,3)])
                    p.beam(col,start+15.37,y,17.5,.34,6.4,10)
                    for dx in (0,12):
                        x=start+dx
                        duct(p,1,[(x,y+3.2,12.5,6.4,10),(x,22,12.5,7.8,10),(x,54,12.5,7.8,10)],col,.35)
                        for m in range(14):
                            p.beam(ICE,x,22.6+m*2.35,22.82,8.3,.58,.62)
                        self.path(k,[(x,44,25),(x,44,17),(x,y,17)],1.,12)
                    self.path(k,[(start+12,y,17),(189,y,16),(161,y,16),(146,7.25+j*4.5,17.7),(139,9.5,17.7)],1.2,17)
            self.path(k,[(s*139,9.5,17.7),(0,9.5,17.7)],1.55,18)
    def surface(self):
        # Empty the front concrete skins in study mode, keep datum lines.
        for k in (1,2,3):
            z=cs.FLOORS[k-1]
            x0,x1,y0,y1,top=[(-138,138,60,111.5,58.25),(-183,189,114.5,155.5,52.6),(-138,138,62,111.5,46.85)][k-1]
            holes=[(x-9.5,x+9.5,y-9.75,y+9.75) for idx,x,y,_ in self.ports if k==idx or (k==3 and idx==1)]
            p=self.part(k+3,'蓄水结构 · '+PHASES[k]+'级池',OUT)
            floor(p,CON,x0,x1,y0,y1,z-(1.8 if k==1 else 2),z,holes)
            if k==2:
                loft(p,CON,[(x0,a,h) for a,h in [(155.5,z),(169,top),(172,top),(172,z-2),(155.5,z-2)]],[(x1,a,h) for a,h in [(155.5,z),(169,top),(172,top),(172,z-2),(155.5,z-2)]])
            else:p.box(ICE,x0,x1,y1,y1+3,z-1.8,top)
            for x,d in [(x0,-1),(x1,1)]:p.box(ICE,x,x+3*d,y0,169 if k==2 else y1+3,z-2,top)
            if k==2:
                for x0s,x1s in [(-183,-141),(141,189)]:p.box(ICE,x0s,x1s,111.5,114.5,z,top)
            if k==3:
                for i in range(-39,40):
                    x=3.5*i
                    for j in range(7):
                        y=65+6.75*j
                        if any(l-1<x<r+1 and a-1<y<b+1 for l,r,a,b in holes):continue
                        p.tube(CON,x,y,z,46.85,1.50,8)
                for i,x,y,zz in self.ports:
                    if i==1:
                        for s in (-1,1):
                            p.beam(SHALE,x+s*9.67,y,42.7,.34,19.5,8.30)
                            p.beam(SHALE,x,y+s*9.92,42.7,19,.34,8.30)
            q=self.part(k+3,PHASES[k]+'级 · 水面',OUT,'w'+str(k))
            # A surface at local z=0. Pond II scales in y from its fixed wall.
            q.box(TINT[k],x0,x1,y0,y1,-.14,0)
            h=self.part(11,'池底投影 · '+PHASES[k],(1,))
            h.rect(TINT[k],x0,x1,y0,y1,z,.31)
            for x in (x0,x1):
                for y in (y0,y1):h.tube(MET,x,y,z,top,.33,6)
        p=self.part(0,'闸墙与闸首 · 34 m 有效宽',OUT)
        for y,s in [(20,-1),(54,1)]:
            for a,b in [(-204,-187),(-161,153),(179,196),(-187,-161),(153,179)]:
                r=y+(4*s if (a==-187 or a==153) else 0)
                edge=y+s*(13.5 if s<0 else 7.9)
                p.box(CON,a,b,r,edge,23,66.8)
                p.box(ICE,a,b,r,edge,66.8,67)
                for z in [67.25,68.06]:p.beam(SHALE,(a+b)*.5,r+.32*s,z,b-a,.12,.12)
                for i in range(int(a),int(b),3):
                    p.tube(MET,i,r+.32*s,67,68.09,.108,6)
                for i in range(int(a),int(b),12):
                    p.beam(SHALE,i,r-.01*s,45,.085,.08,42.)
            for i in range(-130,135,22):
                p.beam(INK,i,y-s*.04,47,.93,.16,35)
                p.beam(BRASS,i,y+s*.96,67.26,1.35,.90,.47)
        for x in (-164,176):
            for y in (12.2,60.45):
                p.beam(INK,x,y,67.55,8,4.1,1.13)
                p.beam(RED,x,y,69,7.7,3.8,1.88)
                p.beam(EDGE,x,y,70,8.1,4.2,.2)
        p.box(INK,-204,-164,20,54,26,49.8)
        p.box(INK,141,196,20,54,22.5,26)
        p=self.part(0,'引航道 · 示意截取',OUT)
        for a,b,z in [(-700,-164,62.1),(176,750,35.)]:
            def wedge(p,lo,hi,z):
                # same meeting line for both bordering surfaces
                p.add([(lo-7.5 if lo in (-164,176) else lo,37,z),
                       (lo-.15 if lo in (-164,176) else lo,20,z),
                       (hi-.15 if hi in (-164,176) else hi,20,z),
                       (hi-7.5 if hi in (-164,176) else hi,37,z),
                       (hi-.15 if hi in (-164,176) else hi,54,z),
                       (lo-.15 if lo in (-164,176) else lo,54,z)],[(0,1,2,3),(0,3,4,5)],'299AAA')
            wedge(p,a,b,z)
            lo,hi=(a,-204) if a<0 else (196,b)
            for y in (-14,54):p.box('299AAA',lo,hi,y,y+34,z-.5,z)
            for y in (-14,88):p.beam(SHALE,(lo+hi)*.5,y,z,hi-lo,2,3.)
            for x in range(lo+12,hi-4,17):
                for y in (18,56):
                    p.beam(ICE,x,y,z,2,1.6,3.3)
                    p.beam(CON,x,y,z+1.51,17,1.5,.64)
        # Wedge under the gate meeting line. Avoid the overlapping planes at equal levels.
        p=self.part(0,'闸室水面',OUT,'w0')
        wedge(p,-164,176,0)
        for y,s in [(20,-1),(54,1)]:
            for base,z in [(-164,62.10),(176,35.)]:
                a=self.part(0,'门龛水线 · '+str(base)+' '+str(s),OUT)
                a.box('299AAA',base-23,base+2.82,y,y+4*s,z-.12,z)
        for base,k in ((-164,0),(176,1)):
            for s in (-1,1):
                b=self.part(9,('上' if k==0 else '下')+'闸首 · 人字门 '+str(s),OUT,'g%d%d'%(k,s))
                L=hypot(19.18,19.18*7.5/17.35);h=49.8 if k==0 else 26
                b.box(INK,0,L,-.68,-.43,h,65.1)
                for x in np.linspace(.23,L-.23,12):b.beam(SHALE,x,0,(65.08+h)/2,.22,1.42,65.08-h)
                for z in np.linspace(h,65,int((65-h)/1.54)+1):b.beam(MET,L*.5,.06,z,L,1.55,.21)
                b.beam(EDGE,L*.5,.0,65.29,L,1.89,.31)
                for y in (-.75,.75):b.beam(BRASS,L*.5,y,66.32,L,.09,.09)
                for x in np.linspace(.1,L-.1,13):
                    for y in (-.75,.75):b.beam(BRASS,x,y,65.8,.09,.09,1.04)
                b.tube(RED,0,0,65,67.3,1.96,14)
    def ships(self):
        with np.load(R/'src'/'cycle_ship.npz') as f:
            for i,c in enumerate(('colors','colors_up')):
                p=self.part(9,('下行' if i==0 else '上行')+' · 内河集装箱船',OUT,'s'+str(i))
                p.v=f['vertices'].tolist();p.f=f['faces'].tolist();p.c=list(map(tuple,f[c].tolist()))


# Director's list: start, view, focus x/y/z, azimuth from -Y, elevation, full width, caption
SHOTS=[
(0,0,0,60,44,-19,32,640,'马道枢纽 · 一线船闸'),
(6,0,'boat',37,58,-27,25,216,'下行船驶近上闸首'),
(10,0,-165,36,56,6,49,116,'开启上闸门'),
(15.3,0,'boat',37,53,-27,34,270,'驶入闸室'),
(23,0,'boat',44,53,18,29,215,'进闸停稳'),
(29.5,0,-164,36,57,25,46,112,'上闸门合拢'),
(35,1,0,72,28,-14,48,284,'一级池蓄水'),
(40,1,0,86,28,16,54,282,'二级池蓄水'),
(45,1,0,72,28,-14,48,284,'三级池蓄水'),
(50,1,122,27,23,-16,46,331,'余水排入下游'),
(55.5,0,176,35,49,9,57,137,'开启下闸门'),
(62,0,'boat',37,36,7,68,237,'货船离开闸室'),
(71,0,'boat',37,36,15,53,249,'驶入下游引航道'),
(80,0,177,35,49,-29,48,140,'下闸门合拢'),
(86,1,0,60,21,-13,46,630,'地下输水系统全貌'),
(90,0,'boat',37,36,26,24,242,'上行船抵达'),
(94,0,176,37,48,23,58,132,'下闸门迎船'),
(100,0,'boat',37,36,-12,70,257,'逆向进闸'),
(110,0,'boat',37,43,-14,69,228,'上行船停稳'),
(118.5,0,176,37,50,10,58,135,'下闸门合拢'),
(125,1,0,71,28,15,48,283,'三级池回灌'),
(130,1,0,86,28,-15,54,283,'二级池回灌'),
(135,1,0,71,28,15,48,283,'一级池回灌'),
(140,1,-115,28,24,15,48,326,'上游补水'),
(145.5,0,-164,38,57,-30,36,135,'开启上闸门'),
(150.6,0,'boat',37,58,-18,33,242,'驶出上闸门'),
(160,0,'boat',37,56,32,29,226,'驶入上游引航道'),
(165,0,-164,38,56,20,42,137,'上闸门合拢'),
(170,0,0,66,41,24,35,556,'一个蓄水与回用周期'),
(180,1,0,50,31,-16,51,620,'单侧主廊道'),
(185,1,-209,26,29,30,37,107,'上游取水 · 两支横向廊道'),
(190,1,0,25,20,18,50,103,'闸底中央分流'),
(195,1,0,38,17,0,73,329,'四区段 · 双排出水'),
(200,2,35,37,24,-22,36,70,'逐孔布置的消能盖板'),
(205,2,33,28.5,25.24,19,8,11,'裙梁与侧向净隙'),
(210,3,57,73,28,34,23,75,'工作阀与备用阀'),
(215,3,40,94,35,-38,28,83,'上翻扩口'),
(220,1,223,29,18,25,37,104,'下游格栅式消能室')]
END=225
def camera(t):
    i=max(n for n,s in enumerate(SHOTS) if t>=s[0])
    a,v,x,y,z,az,el,w,_=SHOTS[i]
    b=SHOTS[i+1][0] if i+1<len(SHOTS) else END
    u=(t-a)/(b-a)
    if x=='boat':x=cs.vessel(t)
    if i==0:x=-48*(1-u)
    if i==28:x=-52*u
    az+=(u-.5)*(5 if w<200 else 7)
    if 35<=t<55.5 or 125<=t<145.5:
        # Leave space at camera right for the synchronized section.
        x+=w*.177*cos(az*pi/180)
        y+=w*.177*sin(az*pi/180)
        w*=1.4
    return (x,y,z),az*pi/180,el*pi/180,w*(1.045-.09*u),v,i
def pose(m,t):
    # translation, Z rotation, scale Y. The keyframes and film share this rule.
    if not m:return (0,0,0,0,1)
    i=int(m[1])
    if m[0]=='w':
        scale=1+(cs.levels(t)[i]-43.6)*1.5/41 if i==2 else 1.
        return (0,114.5*(1-scale),cs.levels(t)[i],0,scale)
    if m[0]=='v':return (0,0,7.02*cs.valve(t,i),0,1)
    if m[0]=='s':return cs.vessel(t),37,cs.levels(t)[0],pi*i,1
    if m[0]=='g':
        s=int(m[2:])
        return ((-164,176)[i]+1.83*7.5/17.35,37+s*19.18,0,pi+s*atan2(17.35,7.5)*(1-cs.gates(t)[i]),1)

def show(p,t,v):
    return v in p.views and (not p.motion.startswith('s') or p.motion==('s0' if t<90 else 's1'))
def flowdirs(model):
    # Markers trace a route and its physical direction, not streamline velocities.
    # k=0 part of the common distribution, k=6 main collector only.
    out=[]
    for k,pts,r,pitch in model.paths:
        a=np.array(pts,float);seg=np.diff(a,axis=0)
        lens=np.linalg.norm(seg,axis=1);d=np.cumsum(lens)
        n=max(1,round(d[-1]/pitch))
        out.append((k,a,seg/lens[:,None],np.r_[0.,d],n,r))
    return out
def markers(routes,t):
    k,u=cs.process(t)
    if k==0:return
    direction=-1 if t<90 else 1
    for j,(code,a,vec,d,n,r) in enumerate(routes):
        if code and code!=k and not (code==6 and k>3):continue
        for m in range(n):
            v=(m+(u*5*direction+j*.121)%1)/n
            pos=v*d[-1]
            if code==0 and a[0,1]==37 and abs(a[0,0])==9 and k<4:
                if pos+9<([0,22.5,10.5,34.5][k]):continue
            h=min(len(d)-2,int(np.searchsorted(d,pos,'right'))-1)
            p=a[h]+vec[h]*(pos-d[h])
            # taper in the last quarter of the step for a clean loop
            size=r*min(1.,v*n*5,(1-v)*n*5,u*14,(1-u)*14)
            yield j,m,p,vec[h]*direction,size
def arrow():
    p=Part(10,'流向')
    # broad triangular tip, narrow stem. +X points along the route.
    p.beam(MINT,-.78,0,0,2.36,.61,.61)
    p.add([(-.1,-1.13,-1.13),(-.1,1.13,-1.13),(-.1,1.13,1.13),(-.1,-1.13,1.13),(2.02,0,0)],[(0,3,2,1),(0,1,4),(1,2,4),(2,3,4),(3,0,4)],MINT)
    return p
