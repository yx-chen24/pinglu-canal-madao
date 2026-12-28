"""Upstream wildlife overpass. Metres. See references/实拍与材质.md.
The survey is unavailable. The centre/orientation are OSM-based. The deck,
main span and crossing width use public figures. Arch rise and bays are inferred.
"""
from palette import *
from valley import ecology_xy,edx,edy,ground,P
from random import Random

def wildlife():
    path=P+'/运河生态廊桥'
    deck=batch(path,'生态廊桥 · 覆土桥面 240 × 20 m')
    ribs=batch(path,'生态廊桥 · 上承式箱拱 130.2 m')
    piers=batch(path,'生态廊桥 · 拱上立柱与边跨')
    edge=batch(path,'生态廊桥 · 外缘栏板和围网')
    planted=batch(path,'生态廊桥 · 微型水洼和枯木')
    rng=Random(319)
    yaw=atan2(edy,edx)
    def pt(u,v,h):return (*ecology_xy(u,v),h)
    def slab(k,m,u,v,z,a,b,c):
        k.box(m,pt(u,v,z),(a,b,c),yaw)
    H=108.55
    R=65.1
    # No pier in the canal. The load paths are indicated externally only.
    def spring(u):return 70.25+31.8*(1.-(u/R)**2)
    def ring(u):
        h=spring(u)
        return [pt(u,v,h+z) for v,z in [(-8.33,0),(8.33,0),(8.72,.30),
                (8.72,3.32),(9.17,3.49),(9.17,3.97),(-9.17,3.97),
                (-9.17,3.49),(-8.72,3.32),(-8.72,.30)]]
    vertices=[];faces=[];prev=None
    for i in range(105):
        u=R*(i/52-1);ri=ring(u)
        n=len(ri);start=len(vertices);vertices.extend(ri)
        if i:
            for j in range(n):
                k=start+j;l=start+(j+1)%n
                faces.append((k-n,l-n,l,k))
        if prev:
            for s in (-1,1):
                k=4 if s==1 else 7
                edge.beam(light,prev[k],ri[k],.18,.17)
        prev=ri
    faces.append(tuple(range(n))[::-1]);faces.append(tuple(range(start,start+n)))
    ribs.add(conc,vertices,faces)
    for side in (-1,1):
        u=side*R
        slab(piers,deep,u,0,67.9,7.97,19.46,5.7)
        slab(piers,conc,u,0,71.14,6.06,19.1,2.47)
        slab(piers,conc,side*118.14,0,103.54,3.72,20.,10.02)
        for a in (12.9,25.96,38.96,52.,R,83.4,101.7):
            u=side*a
            base=spring(a)+3.24 if a<R else (71.48 if a==R else min(ground(*ecology_xy(u,v)) for v in (-8,0,8))-4.8)
            cap=105.61
            if cap<base:continue
            for v in (-7.3,0.,7.3):
                dim=(2.17,2.51) if a==R else (1.39,1.64)
                slab(piers,conc,u,v,(base+cap)/2,*dim,cap-base)
                slab(piers,light,u,v,cap-.25,2.25,2.63,.79)
                for j in (-1,1):
                    piers.beam(conc,pt(u,v,cap-.96),pt(u+.74*j,v,cap+.088),1.69,.54)
                slab(piers,steel,u,v,106.02,1.18,1.34,.19)
            slab(piers,conc,u,0,105.69,2.2,18.7,.51)
            if a>51:
                h=(cap+base)/2
                slab(piers,conc,u,0,h,1.34,14.9,1.13)
        slab(deck,light,0,side*9.64,H-.39,240,.72,.78)
        slab(deck,conc,0,side*7.57,H-1.43,240,2.9,2.05)
        slab(edge,conc,0,side*9.82,H+.214,240,.36,1.38)
        slab(edge,light,0,side*9.82,H+.93,240,.36,.105)
        for u in range(-120,121,3):
            slab(edge,zinc,u,side*9.78,H+1.68,.088,.089,1.6)
            slab(edge,deep,u,side*9.78,H+1.017,.159,.169,.29)
        for j in range(8):
            slab(edge,steel,0,side*9.78,H+1.06+j*.19,240,.027,.026)
        for u in range(-120,120,10):
            slab(edge,light,u,side*9.955,H-.07,.098,.09,1.28)
            slab(edge,deep,u,side*9.88,H-.709,.20,.14,.14)
    slab(deck,conc,0,0,H-.61,240,19.36,1.22)
    for v in (-3.3,0,3.3):
        slab(deck,conc,0,v,H-1.7,240,1.94,1.50)
    slab(deck,earth,0,0,H+.36,240,19.24,.72)
    slab(deck,grass,0,0,H+.80,240,19.24,.16)
    # Earth transitions join both flanks, just short of the first natural trees.
    for s in (-1,1):
        old=None
        for i in range(14):
            u=s*(120+2*i);r=[]
            for v in (-12,-7,0,7,12):
                x,y=ecology_xy(u,v)
                mix=min(1.,i/11.+max(0.,abs(v)-9.6)*.33)
                q=(H+.88)*(1.-mix)+(ground(x,y)-.19)*mix
                r.append((x,y,q))
            if old:
                for j in range(len(r)-1):
                    pts=[old[j],r[j],r[j+1],old[j+1]]
                    deck.add(grass,pts if s>0 else pts[::-1],[(0,1,2),(0,2,3)])
            old=r
    from groves import broadleaf,scatter,trunk
    trees=[]
    for group in (-1,0,1):
        for j in range(35):
            u=-115+j*6.69+rng.uniform(-1.55,1.55)
            v=group*6.35+rng.uniform(-.85,.85)+1.32*sin(.122*u)
            if j%6==2 and group==0:continue
            trees.append((*pt(u,v,H+.78),rng.uniform(.24,.51)))
    for j in range(182):
        u=rng.uniform(-118,118);v=rng.choice((-1,1))*rng.uniform(3,9)
        trees.append((*pt(u,v,H+.82),rng.uniform(.061,.171)))
    scatter(9,trees,broadleaf(2),'生态廊桥 · 覆土植被')
    for i in range(7):
        u=i*34-100;v=3.42*(-1)**i
        outline=[ecology_xy(u+(1.84+.15*cos(j*4))*cos(j*pi/12),v+1.08*sin(j*pi/12)) for j in range(24)]
        planted.xy(pool,outline,H+.867,H+.901)
        for j in range(7):
            k=rng.uniform(.18,.45)
            planted.tube(rock,pt(u+rng.uniform(-1.25,1.25),v+1.21,H+.84),
                         pt(u+rng.uniform(-1.25,1.25),v+1.21,H+1.06),k,7,k*.41)
        planted.tube(trunk,pt(u+3,v+.38,H+1),pt(u+5.51,v+.87,H+1.13),.23,9,.16)
    from detail import mesh_text,to_mesh
    fp=next((p for p in (os.getenv('MADAO_FONT',''),'C:/Windows/Fonts/simhei.ttf',
                         'C:/Windows/Fonts/msyh.ttc') if os.path.isfile(p)),None)
    text=[]
    fnt=bpy.data.fonts.load(fp) if fp else None
    for s in (-1,1):
        normal=Vector((-edy*s,edx*s,0)).to_track_quat('Z','Y')
        if fnt:
            text.append(mesh_text(coll(path),'运河生态廊桥',pt(0,10.072*s,H-.77),normal,1.23,ivory,fnt,.013))
        slab(edge,hedge,0,9.99*s,H-.792,8.48,.12,1.26)
        slab(edge,light,0,10.053*s,H-1.39,8.48,.033,.066)
    if text:to_mesh(text)
    if fnt and not fnt.users:bpy.data.fonts.remove(fnt)
    scene['上游廊桥']='运河生态廊桥。桥面长240 m，宽20 m，主跨130.2 m。中心取 OSM 1527442684。标高和分跨外观估计。'

