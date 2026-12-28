"""Downstream left bank, metres. Interpret the dry and filled photographs together.
Fig.3: the bed turns in plan below the water line. Exposed walls stop in the basin.
See bridge_shot.json for the user-supplied photograph. Locations are approximate.
"""
from palette import *

PATH='07 引航与泄水建筑/下游汇流区'
# Left shoreline at the illustrative 35 m tailwater stage.
EDGE=((196,209.5),(230,210.0),(248,214.7),(260,222.95),(280,228.25),
      (296,233.15),(320,236.23),(346,235.96),(368,235.34),(387,230.46),
      (428,219.73),(448,212.17),(468,205.35),(488,196.48),(526,168.2),
      (548,151.1),(566,135.8),(589,115.9),
      (608,103.6),(633,100.2),(668,99.8),(740,99.8))
def value(x,knots):
    if x<=knots[0][0]:return knots[0][1]
    for i,((x0,a),(x1,b)) in enumerate(zip(knots,knots[1:])):
        if x>x1:continue
        def slope(k):
            if k in (0,len(knots)-1):return 0.
            u=(knots[k][1]-knots[k-1][1])/(knots[k][0]-knots[k-1][0])
            v=(knots[k+1][1]-knots[k][1])/(knots[k+1][0]-knots[k][0])
            return 0 if u*v<=0 else 2*u*v/(u+v)
        t=(x-x0)/(x1-x0)
        return a+(b-a)*t*t*(3-2*t)+(x1-x0)*t*(1-t)*((1-t)*slope(i)-t*slope(i+1))
    return knots[-1][1]

def shore(x):return value(x,EDGE)
def road_y(x):return value(x,((501,297),(512,292),(529,270),(560,231.6),(592,192.0),
                               (611,168.7),(635,141.1),(661,120),(685,111.2),(722,110.3)))
def road_h(x):return value(x,((501,65.5),(530,58.8),(560,53.42),(579,52.26),(604,51.83),
                               (612,51.53),(638,47.23),(677,40.2),(709,39.5)))
def apron():
    # The inner strip is below water. The upper row shares vertices with valley.cut.
    k=batch(PATH,'外弯岸线 · 斜护砌与分缝')
    previous=None
    edging=mat('弯岸 · 低处坡草','556020',.93,0,.35,.14,'283511')
    from weather import slope
    slope(edging,['674924','4f5021','384715','2e3a12','565324'],.281,.147)
    for x in range(196,741,4):
        y=shore(x)
        row=[(x,y-4.2,31.7),(x,y-.36,34.72),(x,y+.70,35.55),
             (x,y+5.2,39.13),(x,y+5.7,39.50)]
        if previous:
            for j,m in enumerate((deep,wet,light,pavement)):
                if 260<x<=296 and j>=2:m=edging
                k.add(m,[previous[j],row[j],row[j+1],previous[j+1]],[(0,1,2),(0,2,3)])
            if 264<=x<=494:
                k.beam(conc,previous[4],row[4],.32,.234)
                k.beam(deep,previous[3],row[3],.203,.152)
            if x%8==0:k.beam(deep,row[1],row[3],.062,.065)
        previous=row
    # Recessed edge of island at X=248 leaves water on both sides of the outlet.
    # Transverse stations: lower left toe, grass edges, lower right toe.
    sections=[
      (196,89,99,169.8,171.65),(212,90.3,100.1,169.8,171.65),(231,92.5,102.7,169.8,171.65),
      (237,93.3,103.4,162.1,171.65),(240,93.7,103.8,146.7,171.65),
      (243,94.1,104.2,140.6,171.65),(247,94.6,104.6,139.1,171.65),
      (250,95.0,105.1,139.0,153.5),(254,95.5,105.6,139,150.2),(260,96.2,106.4,139,149.9),
      (296,101.3,111.4,139,149.9),(327,105.6,115.8,139,149.9),
      (350,108.9,119.1,138.9,149.9),(361,110.4,120.6,138.3,149.6),
      (371,111.7,122.1,136.8,148.8),(378,112.5,123.7,134.9,147.9),
      (383,113,125.3,132.6,147.0),(386,113.1,126.7,130.5,146.1),
      (387,113.1,128.2,129.0,145.8)]
    lawn=mat('分隔岛 · 新草坪','93a446',.94,0,.167,.073,'596827')
    slope(lawn,['7e6d37','706b2e','6a7628','697733','848346'],.215,.066)
    limestone=mat('分隔岛 · 米白护坡','ddd6c4',.89,0,.45,.071,'b2a791')
    from weather import cast
    cast(limestone,'ad9f88','d3c5ab','ece0ca')
    a=batch(PATH,'分隔岛 · 草坪与弧形混凝土护坡')
    b=batch(PATH,'分隔岛 · 施工缝和水际色带')
    def quad(obj,m,A,B,C,D):
        obj.add(m,[A,B,C,D],[(0,1,2),(0,2,3)])
    def edging(p,pp):
        lo,top=p;nlo,ntop=pp
        def band(L,H,t):return tuple(u+(v-u)*t for u,v in zip(L,H))
        for t,u,m in [(-.24,.027,wet),(.027,1,limestone)]:
            quad(a,m,band(lo,top,t),band(nlo,ntop,t),band(nlo,ntop,u),band(lo,top,u))
    prev=None
    for i,(x,l,c,d,r) in enumerate(sections):
        row=[(x,l,35.),(x,c,40.),(x,d,40.),(x,r,35.)]
        if prev:
            edging((prev[0],prev[1]),(row[0],row[1]))
            edging((row[3],row[2]),(prev[3],prev[2]))
            quad(a,lawn,prev[1],row[1],row[2],prev[2])
            count=max(1,round((x-prev[0][0])/7.5))
            if x<=378:
                for j in range(count):
                    for k,m in ((0,1),(3,2)):
                        if k==3 and x<=254:continue
                        v=[Vector(prev[t]).lerp(Vector(row[t]),(j+.3)/count) for t in (k,m)]
                        b.beam(pavement,v[0],v[1],.049,.046)
        prev=row
    # The rounded low concrete apron extends past the planted crown.
    tip=[(387,113.1,145.8),(390,112.69,145.06),(394,111.68,143.92),(398,110.1,142.65),
         (401,109.55,141.45),(404,109.37,140.08),(409,109.47,137.1),
         (415,109.8,132.49),(420,110.65,125.9),(423.2,111.75,119.8),(424.0,112.5,117.1),
         (424.35,113.4,115.4)]
    for x,l,r in tip[1:]:
        t=(424.6-x)/37.6
        h=35+5*t**.94
        mid=l+(r-l)*.476
        row=[(x,l,35.),(x,mid-.40*t,h),(x,mid+.40*t,h),(x,r,35.)]
        edging((prev[0],prev[1]),(row[0],row[1]))
        edging((row[3],row[2]),(prev[3],prev[2]))
        quad(a,limestone,prev[1],row[1],row[2],prev[2])
        prev=row
    a.add(limestone,prev,[(0,1,2),(0,2,3)])
    a.xy(deep,[(x,l) for x,l,*_ in sections]+[(x,l) for x,l,r in tip[1:]]+
              [(x,r) for x,l,r in tip[1:][::-1]]+[(x,r) for x,l,c,d,r in sections[::-1]],24,34.96)
    # Water-side buttress behind the island and discrete tree props.
    a.block(conc,196,209,91,171.7,26,39.9)
    props=batch(PATH,'岛上幼树 · 支架')
    bark=mat('支架 · 木桩','766041',.88)
    for x,y,h in trees():
        for j in range(3):
            theta=j*2*pi/3
            props.tube(bark,(x+.91*cos(theta),y+.91*sin(theta),39.95),
                          (x+.105*cos(theta),y+.105*sin(theta),42.08),.042,7)
        props.tube(dark,(x,y,41.92),(x,y,42.03),.151,9)

def trees():
    # Recessed near the wall at the upstream end, running out along
    # the grass edge close to the rounded tip. Keep tree props on the turf.
    return [(216.1+10.35*j+.59*cos(j*3.16),120.4-.47*j+.062*j*j+1.13*sin(j*3.65),
             .84+.128*cos(4.2*j)+.092*sin(j*2.21)) for j in range(15)]

def drop():
    # Raised intermediate reach, exposed ogee face, submerged toe and two
    # separate 41 m walls. Three sluice openings are far upstream only.
    a=batch(PATH,'跌水 · 中间渠道延长段与消力池底')
    b=batch(PATH,'跌水 · 左右侧墙与压顶',.046)
    c=batch(PATH,'跌水 · 分缝、泄水孔与挂痕')
    a.block(conc,217,373,173,208,18,22)
    a.block(pavement,212,284,174.5,206.5,22,46.5)
    batch('08 各分区水面','桥下中间渠道 · 蓄水面').block(aqua,212,284,174.5,206.5,46.5,52.2)
    a.block(conc,284,289,174.5,206.5,22,52.59)
    a.block(floor,298,373,174.5,206.5,20.8,22.18)
    ox_wall=mat('侧墙 · 暖色水线','997143',.92,0,.76,.032,'835836')
    # Top and toe in profile. Streaks on the dry concrete, no simulated flow.
    stages=[(289,52.59),(289.68,52.50),(290.43,52.24),(291.18,51.71),(291.7,51.00),
            (292.1,50.08),(296.8,34.2),(299.1,26.3),(300.2,24.3),(301.8,23.),(304,22.18)]
    a.xz(deep,[(289,19.6)]+stages+[(304,19.6)],174.5,206.5)
    shade=mat('跌水 · 水渍和冲刷','e6d6b7',.81,0,.20,.055,'504d39')
    from weather import Surface
    t=Surface(shade)
    # Weathering follows the slope, with a band of lime scale and a dark
    # damp toe. Reuse the built-in CC0 scan, no baked-in sky or reflections.
    run=t.noise(.395,-1330,660,6,.72,.32,(.055,1.12,.033))
    grain=t.noise(1.35,-1330,283,4,.68,.23,(.42,1.77,.52))
    crust=t.noise(2.34,-1320,-81,4,.7,.28,(.096,.088,1.))
    salt=t.ramp(run,-941,648,(.245,'efe1bf'),(.41,'d6c799'),(.518,'9a8b6b'),(.605,'66664a'),(.72,'43382c'))
    warp=t.ramp(grain,-931,226,(.27,'574f39'),(.492,'a09777'),(.638,'f5edd1'),(.72,'fee7cd'))
    filaments=t.ramp(crust,-928,-56,(.24,'564934'),(.53,'aa9e7c'),(.59,'fff1dd'))
    base=t.blend(t.blend(salt,warp,.59,-508,641),filaments,.395,-289,528)
    xyz=t.make('ShaderNodeSeparateXYZ',-1460,-597);t.link(t.co.outputs['Position'],xyz.inputs[0])
    d=t.scalar('MULTIPLY',t.scalar('SUBTRACT',xyz.outputs[2],34.61,-1024,-584),.055,-797,-583)
    grad=t.ramp(d,-546,-521,(.0,'504c30'),(.123,'9c9276'),(.343,'dfccb4'),(.732,'ece1c4'),(.96,'fff5e1'))
    t.color(t.blend(base,grad,.78,107,405))
    t.normal(t.bump(crust,.33,.016,110,-427,t.bump(grain,.46,.027,-389,-180)))
    t.finish(.71)
    for i,((x,z),(xx,zz)) in enumerate(zip(stages,stages[1:])):
        c.add(shade,[(x+.016,174.5,z+.015),(xx+.016,174.5,zz+.015),
                     (xx+.016,206.5,zz+.015),(x+.016,206.5,z+.015)],[(0,1,2),(0,2,3)])
        if i==5:
            for j in range(1,9):
                k=j/9
                pt=x+(xx-x)*k+.049
                c.beam(deep,(pt,174.5,z+(zz-z)*k),(pt,206.5,z+(zz-z)*k),.075,.062)
    for s in (-1,1):
        y=190.5+s*17.5
        foot=190.5+s*16.
        outer=190.5+s*19.
        b.xz(conc,[(217,20),(217,61.9),(278,61.9),(302,41),(373,41),(373,20)],foot,outer)
        for x,z,xx,zz in ((217,62,278,62),(278,62,302,41.10),(302,41.10,373,41.10)):
            c.beam(light,(x,y,z),(xx,y,zz),3.09,.2)
        rails(c,(217,y),(277.9,y),62.1,paint=steel)
        # Small end pilaster visible beside the diagonal joint, and a
        # damp band along the lower wall. No extra pier across the channel.
        v=outer+s*.398
        c.box(conc,(276.69,v,46.93),(2.338,.921,29.974))
        c.box(light,(276.69,v,61.966),(2.41,1.092,.196))
        for j in range(1,9):
            c.box(joint,(247.7,outer+.014*s,35.78+2.85*j),(57.42,.035,.037))
        c.box(wet,(324.,outer+.017*s,35.51),(97.,.038,.296))
        c.box(ox_wall,(324.,outer+.019*s,35.725),(97.,.041,.123))
        for j in range(1,16):
            x=217+j*10
            z=min(61.89,max(41,61.90-(x-278)*20.9/24))
            c.box(pavement,(x,y,(z+35)*.5),(.055,3.032,z-35))
            if x<277 or x>303:c.box(deep,(x,y,z+.202),(.065,3.07,.021))
        b.block(wet,281,373.02,foot-s*.013,outer+s*.013,34.39,35.51)
        for x in range(307,373,8):
            for v in (outer,foot):
                c.tube(deep,(x,v-.025,39.45),(x,v+.025,39.45),.099,9)
    # Boundary spurs and aprons under the bank return.
    a.block(conc,196,217,209.45,218.2,22,38.5)
    a.xy(pavement,[(216,209.4),(259,209.4),(259,218),(244,215.8),(218,212.2)],21,36.0)
    # Return wall in the gap between the left bank and the chute. The
    # near edge is a vertical, streaked face below a green netted incline.
    # Extent by W / X2 only. The sloping water-level toe stays clear of
    # stormwater returning from the downstream side of the island.
    ox=mat('岸墙 · 竖向铁锈挂痕','c6ab7a',.82,0,.36,.024,'936137')
    t=Surface(ox)
    r1=t.noise(.477,-1405,483,5,.57,.29,(.013,.924,.042))
    r2=t.noise(3.13,-1382,39,5,.676,.63,(.1,1.,.268))
    ochre=t.ramp(r1,-1027,450,(.204,'eee2cb'),(.384,'d6bb93'),(.49,'99765b'),(.55,'b98043'),(.699,'695a48'),(.784,'5c5145'))
    grain=t.ramp(r2,-1059,7,(.11,'66563d'),(.531,'dad8bf'),(.75,'ffecca'))
    t.color(t.blend(ochre,grain,.541,-385,359));t.normal(t.bump(r2,.332,.021,-405,-196));t.finish(.88)
    net=mat('跌水翼墙 · 绿色防护网','13806f',.875,0,.57,.028,'036354')
    seam=mat('跌水翼墙 · 搭接带','147863',.87,0,1.63,.008,'0c533d')
    wing=batch(PATH,'跌水翼墙 · 护网、转角与水渍')
    def crest(x,v):
        # Eased bench directly beneath the road bridge. Four corner
        # stations describe the small return seen in front of the end pier.
        zs=value(x,((196,54.47),(214,53.91),(224,53.39),(236,51.76),
                    (241,51.65),(259,46.19)))
        y=209.45+v*(19.17+.176*(259.-x))
        rise=(1.32+max(0.,246-x)*.209)*v**3.4
        return Vector((x,y,zs+rise+.067*cos(v*51.3+x*.23)))
    for x in range(196,259):
        def foot(x):
            y1=crest(x,0).y;y2=crest(x,1).y
            return [(x,y1,26.),(x,y2,26.),tuple(crest(x,1)-Z*.49),tuple(crest(x,0)-Z*.49)]
        # Base below the curved protective cover.
        def bed(u):
            f=foot(u);f[2]=(u,f[2][1],41.48);f[3]=(u,f[3][1],41.48)
            return f
        wing.segment(conc,bed(x),bed(x+1))
        for k in range(12):
            v=k/12.;w0=(k+1)/12.
            L=[crest(x,v),crest(x+1,v),crest(x+1,w0),crest(x,w0)]
            wing.add(net if k<11 else pavement,L,[(0,1,2),(0,2,3)])
            if k%2==0:wing.beam(seam,L[0],L[1],.084,.061)
            if x in (224,236,241,258):wing.beam(seam,L[1],L[2],.151,.078)
            if x==258:
                u=Vector((259.02,L[1].y,28.));v2=Vector((259.02,L[2].y,28.))
                wing.add(ox if k<9 else conc,[u,v2,L[2]+Vector((.02,0,0)),L[1]+Vector((.02,0,0))],[(0,1,2),(0,2,3)])
                wing.beam(light,L[1],L[2],.216,.195)
        for f0 in (0,1):
            p,q=crest(x,f0),crest(x+1,f0)
            wing.add(conc,[Vector((p.x,p.y,41.46)),Vector((q.x,q.y,41.46)),q,p],[(0,1,2,3) if not f0 else (3,2,1,0)])
        wing.beam(conc,crest(x,0),crest(x+1,0),.163,.286)
    for k in range(12):
        A,B=crest(196,k/12),crest(196,(k+1)/12)
        wing.add(conc,[A,B,Vector((B.x,B.y,41.46)),Vector((A.x,A.y,41.46))],[(0,1,2,3)])
    wing.block(wet,259,259.086,209.46,223.32,34.3,35.39)
    a.block(conc,245,251,151,172,25,40.02)
    a.block(conc,239,248,145.2,171.8,26,39.45)
    for y in (154,160,166):c.box(deep,(251.019,y,37.54),(.05,.05,4.94))


def road_section(x):
    """Normal coordinates across the service road, common to formation, edges and drains."""
    y=road_y(x)
    dy=(road_y(x+.08)-road_y(x-.08))/.16 if x>501. else 0.
    f=math.sqrt(1+dy*dy)
    z=road_h(x)+.285
    k=min(1.,max(0.,(x-501)/26.),max(0.,(720-x)/43.))
    width=3.51+1.82*k
    def point(d,r=0):
        return (x-d*dy/f,y+d/f,z+r)
    return point,width

def riverside_road(ground):
    """Graded service road. Both shoulders intersect the hillside, even on the outside of the bend."""
    a=batch(PATH,'临水公路 · 路面与支挡')
    b=batch(PATH,'临水公路 · 防撞墙与泄水孔')
    v=batch(PATH,'临水公路 · 路堑边沟和边坡')
    face=mat('路缘 · 砂灰混凝土','d9c293',.87,0,.864,.013,'948366')
    cap=mat('路缘 · 风化压顶','ddceb3',.84,0,.614,.008,'bdb49d')
    bitumen=mat('临水路面 · 颗粒','68655a',.87,0,.129,.006,'47493e')
    for n in bitumen.node_tree.nodes:
        if n.type=='TEX_NOISE' and n.inputs['Scale'].default_value>.2:
            n.inputs['Scale'].default_value=9.3
    from weather import Surface
    t=Surface(bitumen)
    mus=t.noise(.253,-1402,650,5,.69,.4)
    mineral=t.ramp(mus,-1020,596,(.22,'545449'),(.49,'646359'),(.69,'6f7167'))
    rough=t.noise(12.05,-1304,90,3,.59,.22)
    wear=t.ramp(rough,-949,88,(.27,'424440'),(.45,'9d9a8e'),(.68,'d6ccb6'))
    photo,detail=t.scans('concrete_wall_007',4.21,-1237,-350)
    colour=t.blend(mineral,wear,.41,-633,476)
    t.color(t.blend(colour,t.scalar('MULTIPLY',photo,3.9,-471,-27),.266,-121,438))
    t.normal(t.bump(rough,.43,.004,-99,-468,t.bump(detail,.274,.008,-587,-521)))
    t.finish(.894)
    edge=mat('边沟 · 浅积尘','b7ab96',.91,0,.71,.018,'898575')
    hedgemat=mat('临水近坡 · 草甸','939443',.96,0,.19,.145,'464a21')
    from weather import slope
    slope(hedgemat,['826b35','6b761f','465329','374a1e','718331'],.302,.101)
    prev=None
    def strip(k,m,a,c,d,e,reverse=False):
        verts=[a,c,d,e]
        k.add(m,verts[::-1] if reverse else verts,[(0,1,2),(0,2,3)])
    def toe(x,y):return (x,y,ground(x,y)-.48)
    for index in range(2*501,2*720+1):
        x=index*.5
        p,w=road_section(x)
        lane=[p(d,h) for d,h in ((-w-.84,-.077),(-w-.27,-.06),(-w,-.059),
              (-w+.21,-.05),(0,0),(w-.21,-.05),(w,-.059),(w+.27,-.06),(w+.84,-.077))]
        sides={}
        for s in (-1,1):
            def q(d,h):return p(s*(w+d),h)
            A=q(1.75,0);B=q(3.42,0)
            shoulder=[q(.84,-.077),q(1.17,-.102),q(1.75,-.136),
                     (B[0],B[1],min(B[2]-.15,ground(*B[:2])+.064)),toe(*q(4.84,0)[:2])]
            # Cast barrier with a sloping traffic face and a small top bevel.
            barrier=[q(a,h) for a,h in ((.118,-.096),(.118,.092),(.236,.27),
                      (.364,.427),(.478,.952),(.513,.991),(.792,.991),(.833,.95),(.833,-.125))]
            if s>0:
                # Low curb on the inland side, as in the foreground of W.
                barrier=[q(a,h) for a,h in ((.12,-.091),(.12,.145),(.21,.18),(.72,.16),(.82,-.12))]
            channel=[q(a,h) for a,h in ((.83,-.018),(1.04,-.02),(1.04,-.13),(1.53,-.13),(1.53,-.028),(1.67,-.028))]
            sides[s]=(shoulder,barrier,channel)
        if prev is not None:
            for j,m in enumerate((face,edge,cap,bitumen,bitumen,cap,edge,face)):
                strip(a,m,last[j],lane[j],lane[j+1],last[j+1])
            for s in (-1,1):
                shoulder,barrier,channel=sides[s]
                ps,pb,pc=prev[s]
                for j,m in enumerate((deep,face,hedgemat,grass)):
                    strip(v,m,ps[j],shoulder[j],shoulder[j+1],ps[j+1],s<0)
                for j,m in enumerate((cap,face,deep,face,cap)):
                    strip(v,m,pc[j],channel[j],channel[j+1],pc[j+1],s<0)
                if not (516<x<=691):continue
                for j in range(len(barrier)-1):
                    m=cap if j in [1,4,5] else face
                    strip(b,m,pb[j],barrier[j],barrier[j+1],pb[j+1],s>0)
                    if x%6==0:
                        k=Vector(barrier[j]);l=Vector(barrier[j+1])
                        b.beam(pavement,k,l,.023,.028)
                if index in (1033,1382):
                    pts=pb if index==1033 else barrier
                    b.add(face,pts if (index==1033)==(s>0) else pts[::-1],[tuple(range(len(pts)))])
                if x%6==0:
                    b.box(deep,q(.128,.05),(.097,.093,.064))
                    b.beam(pavement,q(.018,-.046),q(1.013,-.046),.019,.021)
                if x%14==0 and s==-1:
                    b.tube(ivory,q(.631,.973),q(.631,1.168),.071,9)
                    b.tube(red,q(.631,1.168),q(.631,1.315),.076,9)
                if s<0 and 537<x<622:
                    # Secondary retaining lip, running parallel below the carriageway.
                    def edgepoint(point,width):
                        u,y,_=point(-width-13.88)
                        return Vector((u,y,ground(u,y)+.791))
                    k=edgepoint(p,w);l=edgepoint(prevp,prevw)
                    b.beam(pavement,l-Z*.57,k-Z*.57,.245,1.445)
                    b.beam(face,l+Z*.148,k+Z*.148,.273,.09)
        prev=sides;last=lane;prevp=p;prevw=w

def verge(ground,grade):
    """Road verge and erosion-control planting. Grasses share four small
    mesh prototypes. Locations are on the saved triangulated land, not DSM."""
    from groves import scatter
    from random import Random
    rng=Random(7236);U=rng.uniform
    foliage=[mat('岸草 · %d'%i,col,.91) for i,col in enumerate(('242b15','3e4522','303918',
                '454e1d','525b23','63632e','787135','97824b','a39259'))]
    green=[mat('坡草 · %d'%i,col,.952) for i,col in enumerate(('2c3719','344519','40541f','3b491e','52592c','52632f','5e6b36'))]
    reed=mat('岸草 · 芒穗','baa370',.93)
    # A thin grass blade transmits some of the back light. Without this
    # component grazing views of the steps would see almost black blades.
    for m0 in foliage+green+[reed]:
        tree=m0.node_tree;nodes=tree.nodes
        surf=nodes.get('Principled BSDF')
        surf.inputs['Subsurface Weight'].default_value=0.
        back=nodes.new('ShaderNodeBsdfTranslucent')
        back.location=(-250,-216)
        back.inputs['Color'].default_value=tuple(min(.88,a*2.67) for a in m0.diffuse_color[:3])+(1.,)
        emit=surf.inputs.get('Emission Color')
        if emit:
            emit.default_value=tuple(m0.diffuse_color);surf.inputs['Emission Strength'].default_value=.117
        mix=nodes.new('ShaderNodeMixShader');mix.location=(280,94)
        mix.inputs[0].default_value=.28
        tree.links.new(surf.outputs[0],mix.inputs[1]);tree.links.new(back.outputs[0],mix.inputs[2])
        out=nodes.get('Material Output');out.location=(620,68)
        tree.links.new(mix.outputs[0],out.inputs['Surface'])
    def clump(k):
        b=Batch()
        for j in range((37,49,29,47,53,41)[k]):
            theta=U(0,pi*2)
            out=Vector((cos(theta),sin(theta),0))
            w=Vector((-sin(theta),cos(theta),0))
            el=U(-.12,.17)
            base=out*U(.015,.335)+w*U(-.21,.21)-.23*Z
            l=U(.37,1.062)*(1.12 if k==1 else .92)
            a=U(.24,.81)
            shape=U(.02,.046) if k<4 else U(.023,.051)
            col=rng.choice(green) if k>3 else foliage[rng.choice(((0,0,1,1,3,5,2,1),(2,2,1,4,4,6,7),(1,3,5,5,6,7,8),
                                        (0,2,3,4,3,4,1,3))[k])]
            verts=[]
            for u in (0.,.38,.67,.92,1.):
                p=base+out*(u*u*a*l)+Z*((1.19*u-.32*u**3)*l)+w*(el*u*u)+Vector((-.119*u*u,.04*u*u,0.))
                d=w*shape*(1.-.98*u**1.6)
                verts.extend([p-d,p+d])
            b.add(col,verts,[(j,j+1,j+3,j+2) for j in (0,2,4,6)])
            if j%9==0 and k in (1,2):
                p=verts[-1]
                b.add(reed,[p+w*.021,p-w*.026,p+Z*.157+out*.126],[(0,1,2)])
        me=bpy.data.meshes.new('草丛原型 %d'%k)
        me.from_pydata(b.v,[],b.f)
        for m in b.ms:me.materials.append(m)
        me.polygons.foreach_set('material_index',b.ids);me.update()
        return bpy.data.objects.new('岸草原型 %d'%k,me)
    pts=[[] for i in range(6)]
    def push(x,y,l,k):
        j=0 if k<-.51 else (1 if k>.82 else rng.choice([0,0,2,3,3,3,1]))
        if rng.random()<.815:j=rng.choice((4,4,5))
        pts[j].append((x,y,ground(x,y)-.034,l))
    # Mix dense wet clumps, trimmed turf and dry bare spots. Keep the
    # outboard barrier exposed along parts of the bend in W.
    for i in range(58326):
        x=U(462,635)
        p,w=road_section(x)
        if x<501:
            u=x;v=U(shore(u)+6.,256.)
        else:
            d=U(7.32,61.) if i%6 else -U(7.5,14.7)
            u,v,_=p(-d)
        if not (439<u<640 and 6.4<v-shore(u)<124):continue
        if v>road_y(u)+24 or u<508 and v>258:continue
        dist=(road_y(u)-v)/hypot(1,road_y(u+.5)-road_y(u-.5))
        if abs(dist)<w+1.69:continue
        if 593<u<672 and 161<v<222 and dist<0:continue
        k=sin(.151*u+.233*v)+sin(.297*u-.168*v)+U(-.71,1.2)
        if k<-.78 or (dist<-7 and i%4==0):continue
        l=U(.55,1.32)*(.962+.20*sin(u*.4-v*.13)+.179*k)
        if dist<0:l*=.34
        if abs(dist-19.15)<1.4:l*=.46
        push(u,v,l,k)
    for i in range(33347):
        x=U(223,478)
        v=U(3,37.)
        if x<264 and (v<14 or x<242 and v>29):continue
        if any(abs(v-q)<.788 for q in (11.,24.,33.)):continue
        if any(abs(x-q)<.782 for q in (264,294,362,432,454)):continue
        y=shore(x)+5.7+v
        k=sin(.14*x+.31*y)+sin(.41*x-.22*y)+.53*cos(.88*x+.34*y)+U(-.79,.886)
        if k<-.4 or y>267.5:continue
        tall=.27 if x<265 else .68
        push(x,y,U(.59,1.46)*tall*(1.+.226*k),k)
    # Short, bent grasses on the narrow verge of the upper left-bank road.
    # Sample the very same segments as the sloping shoulder, and keep clear 
    # of the drainage channel, marker and lamp pedestals.
    for i in range(21037):
        x=U(-160.95,189.84);y=U(212.75,217.24)
        if 216.02<y<216.57:continue
        if abs(x+91.9)<.45 and y>215.28:continue
        if y>216.82 and abs(((x+182.+15.)%30)-15.)<.37:continue
        z=grade(x,1)+.02
        z+=(-.92+.63*(y-212.68)/3.44) if y<216.25 else -.18+.02*(y-216.48)/.84
        k=sin(x*.51+1.26*y)+.52*cos(.745*x-.495*y)+.41*cos(5.*x+3*y)+U(-.75,.88)
        if k<-.65:continue
        j=rng.choice((0,3,3,2,1)) if k<.45 else rng.choice((2,1,2,1,3,3))
        l=U(.31,.67)*(1.+.167*k)
        # Keep the inside strip at the spillway lip trimmed, but retain
        # the longer roadside grasses between the gutter and kerb.
        if x < -113. and y < 214.75:
            l*=.29+.71*max(0.,y-213.75)
        pts[j].append((x,y,z-.029,l))
    # Road-side photograph shows tall tufts flanking the service steps
    # and much shorter cover on the upper open terraces.
    from lookout import point,profile,D
    for i in range(18430):
        d=U(.28,56); u=U(-13.,14.)
        if -.978<u<1.03 or D-.68<u<D+.68:continue
        if abs(d-40.15)<1.09:continue
        x,y,z=point(d,u,profile(d))
        z0=ground(x,y)
        if u<0:
            g=min(1.,max(0.,(-u-.858)/5.942))
        elif u>D:
            g=min(1.,max(0.,(u-D-.598)/5.742))
        else:g=0.
        z=(z-.118)*(1.-g)+(z0+.092)*g
        if 1.<u<D:z-=.044
        if g==1:z=z0
        noise=sin(x*.672+y*.427)+.62*sin(.842*x-.369*y)+.33*cos(2.3*y+.63*x)
        rim=min(1.,max(0.,(12.-abs(u-1.47)+noise*2.)/7.15))
        if rng.random()>rim*(.73+.16*noise):continue
        a=(.79 if d<24 else .584 if d<39. else .271)*(.32+.5*rim+.151*noise)
        l=U(.4,1.29)*a*(1+.24*sin(x*.77+y*.23))
        if min(abs(u),abs(u-D))<1.4:l*=.47
        if abs(d-39.)<2. and u>2.:l*=.34
        if d>31 and i%2:continue
        pts[rng.choice((0,1,2,3,4,4,5,5,4,5))].append((x,y,z-.032,l))
    for k in range(len(pts)):
        scatter(16+k,pts[k],clump(k),'近岸坡草 %d'%k)
