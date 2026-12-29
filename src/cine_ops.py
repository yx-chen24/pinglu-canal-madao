"""06 的闸顶检修道。坐标对应 locks.py，量测和巡检为情景演示。
全部零件使用局部米制坐标。每人、每车和设备都有独立原点，可单独移动。
车辆均为驻车状态，实拍只用来核对设施布置，车身与工装不指代具体单位或车型。
"""
import bpy
from math import pi, cos, sin, radians
from mathutils import Vector
from form import Batch, mat, linear

ROAD = 66.82 + .043/2
LABEL = '06 运维现场'
TAU = 2*pi


def palette():
    def new(label, color, rough=.53, metal=0., tex=None, glow=None):
        m=mat('运维｜'+label, color, rough, metal, *(tex or ()))
        if glow:
            b=m.node_tree.nodes.get('Principled BSDF')
            b.inputs['Emission Color'].default_value=linear(glow[0])
            b.inputs['Emission Strength'].default_value=glow[1]
        return m
    return dict(
        navy=new('靛蓝工装','273C56',.78,0,(35,.00015,'172336')),
        blue=new('蓝灰工装','48677E',.78,0,(32,.00015,'253C55')),
        black=new('包边与底盘','192025',.49,.18),
        rubber=new('橡胶','292829',.76,0,(18,.0003,'151517')),
        leather=new('防砸鞋','392F29',.62),
        slate=new('橡胶护角','46484A',.64),
        amber=new('橙红网眼背心','FF651D',.64,0,(47,.00012,'E3380A')),
        lime=new('荧光黄绿背心','D3EB47',.63,0,(40,.00012,'9ABD24')),
        ref=new('反光布','DAE2DA',.29,.24), yellow=new('安全黄','F9AE0D',.37),
        red=new('安全红','CE3219',.39),white=new('象牙白','EEF0E9',.33),
        skin=new('面部','B47957',.62),lip=new('唇线','744739',.65),
        glove=new('手套','9B9687',.69),glass=new('防护镜','162B35',.15,.38),
        body=new('珍珠白车漆','E4E6E0',.27,.19),
        orange=new('橙黄车漆','E99018',.28,.15),
        steel=new('拉丝铝','B7BFC0',.35,.73),gun=new('镀锌护架','838C90',.38,.75),
        tint=new('隔热车窗','243B45',.14,.42), cyan=new('工具箱','107780',.48),
        stripe=new('湖蓝色腰线','16577C',.32,.16), plate=new('号牌蓝','1A427B',.34),
        lens=new('镜头镀膜','0D2722',.12,.37), display=new('记录屏','6B9EAB',.24),
        lamp=new('前照灯','C6D3D6',.2,.41,glow=('FFEBCD',.06)),
        rear=new('尾灯','A70910',.21,.19,glow=('EF0A08',.08)),
        flash=new('警示灯','F87709',.23,.16,glow=('FF6B02',.5)),
        signal=new('交通锥','F44814',.59), teal=new('水准仪','569783',.33))


class Part(Batch):
    def __init__(self, m):
        super().__init__()
        self.m=m
        self.smooth=[]

    def loft(self, material, rings, finish=True):
        # Rings progress in +Z and run CCW seen from above.
        n=len(rings[0])
        k=(len(rings)-1)*n
        faces=[tuple(reversed(range(n))),tuple(range(k,k+n))]
        for j in range(0,k,n):
            for i in range(n):
                a=j+i
                b=j+(i+1)%n
                faces.append((a,b,b+n,a+n))
        if finish:self.smooth.extend(range(len(self.f)+2,len(self.f)+len(faces)))
        self.add(material,[p for row in rings for p in row],faces)

    def oval(self,m,rows,n=16):
        self.loft(m,[[(x+u*cos(TAU*i/n),y+v*sin(TAU*i/n),z) for i in range(n)]
                     for x,y,z,u,v in rows])

    def egg(self,m,p,rx,ry,rz,n=14):
        x,y,z=p
        self.oval(m,[(x,y,z+rz*sin(a),rx*cos(a),ry*cos(a))
                     for a in map(radians,(-85,-62,-38,-15,9,33,57,80,87))],n)

    def bent(self,m,points,r,n=10):
        for start,stop in zip(points,points[1:]):
            self.tube(m,start,stop,r,n)

    def rounded(self,m,rows):
        # Horizontal sections defined by (z, rear, nose, half width, radius).
        rings=[]
        for z,x0,x1,w,r in rows:
            ring=[]
            for j,(x,y) in enumerate(((x1-r,w-r),(x0+r,w-r),(x0+r,r-w),(x1-r,r-w))):
                for k in range(4):
                    a=(j+k/3)*pi/2
                    ring.append((x+r*cos(a),y+r*sin(a),z))
            rings.append(ring)
        self.loft(m,rings,False)

    def mount(self,c,label,x,y,yaw=0,scale=1.,bevel=0):
        name='运维 · '+label
        me=bpy.data.meshes.new(name)
        me.from_pydata(self.v,[],self.f)
        for m in self.ms:me.materials.append(m)
        me.polygons.foreach_set('material_index',self.ids)
        for i in self.smooth:me.polygons[i].use_smooth=True
        me.update()
        o=bpy.data.objects.new(name,me)
        c.objects.link(o)
        o.location=(x,y,ROAD)
        o.rotation_euler[2]=radians(yaw)
        o.scale=(scale,)*3
        if bevel:
            be=o.modifiers.new('边缘倒角','BEVEL')
            be.width=bevel
            be.segments=2
            be.limit_method='ANGLE'
            be.angle_limit=.72
            be.harden_normals=True
            no=o.modifiers.new('加权法线','WEIGHTED_NORMAL')
            no.keep_sharp=True
        return o


def worker(m,pose,vest,hat,shirt):
    """Local +X faces forward. Wrist and elbow coordinates follow the held tool."""
    b=Part(m)
    cloth,jacket,hard=m[shirt],m[vest],m[hat]
    dark,ref=m['navy'],m['ref']
    for s in (-1,1):
        # The two heels are staggered slightly. The sole rests on the asphalt.
        x=s*(.102 if pose=='survey' else .054)
        y=s*.154
        for mat,z,h,r in ((m['rubber'],.014,.014,.06),(m['leather'],.053,.032,.057)):
            b.oval(mat,[(x+.044,y,z-h,.140,r*.95),(x+.045,y,z,.141,r),
                        (x+.024,y,z+h,.115,r*.95)])
        b.egg(m['leather'],(x-.008,y,.105),.089,.061,.085)
        for q in range(3):
            b.beam(m['slate'],(x+.058+q*.016,y-.031,.141-q*.013),
                   (x+.052+q*.016,y+.033,.142-q*.013),.007)
        def leg(z,w):
            t=(z-.129)/.818
            return (x*(1-t)+.034*sin(pi*t)-.022*t,y-.050*s*t,z,w,w*.90)
        b.oval(dark,[leg(z,r) for z,r in ((.128,.067),(.166,.086),(.192,.074),(.224,.08),
                    (.343,.083),(.413,.085),(.473,.081),(.499,.093),(.523,.085),(.565,.091),
                    (.69,.105),(.82,.115),(.935,.116),(.966,.108))])
        b.oval(ref,[leg(.294,.084),leg(.325,.0845)])
        u,v,_,_,_=leg(.685,0)
        b.box(dark,(u,v+s*.08,.685),(.127,.04,.144))
        b.box(cloth,(u,v+s*.103,.742),(.13,.009,.029))
    lean=.095 if pose=='survey' else .018
    b.egg(dark,(-.018,0,.933),.146,.209,.133)
    # Reflective tapes share the same cross-sections as the garment, even on
    # the inclined back of the surveyor. Assign the belt faces directly.
    rows=[(-.013,0,.982,.156,.207),(-.012,0,1.015,.157,.211),
          (-.003,0,1.056,.154,.207),(0,0,1.098,.15,.201),
          (lean*.24,0,1.151,.154,.206),(lean*.42,0,1.193,.155,.212),
          (lean*.64,0,1.251,.156,.217),(lean,0,1.345,.155,.222),
          (lean,0,1.424,.138,.22),(lean-.01,0,1.463,.114,.193),(lean,0,1.493,.102,.147)]
    k=len(b.f)+2
    n=36
    b.oval(jacket,rows,n)
    i=b.ms[ref]
    for j in range(len(rows)-1):
        for a in range(n):
            if j in (2,4) or (j>=5 and a in (3,14,21,32)):
                b.ids[k+j*n+a]=i
    b.oval(dark,[(-.013,0,.982,.157,.208),(-.013,0,.991,.158,.21)],n)
    for t in (-1,1):
        b.bent(m['slate'],[(x+w,.006*t,z) for x,_,z,w,_ in rows[:-1]],.004,6)
    b.box(m['stripe'],(lean+.147,.061,1.32),(.012,.051,.043),-.18)
    b.box(ref,(lean+.154,.061,1.322),(.004,.048,.009),-.18)
    b.box(dark,(lean+.158,.003,1.359),(.006,.009,.028))
    b.tube(m['skin'],(lean,0,1.44),(lean+.02,0,1.608),.065,14)
    b.tube(dark,(lean,0,1.456),(lean,0,1.523),.093,14,.084)
    hx=lean+.083 if pose=='survey' else lean+.018
    hz={'survey':1.605,'tablet':1.606}.get(pose,1.634)
    # Skull, ears, shaded brow, hard hat suspension band and safety spectacles.
    b.oval(m['skin'],[(hx+.042,0,hz-.107,.049,.047),(hx+.029,0,hz-.082,.069,.073),
            (hx+.01,0,hz-.034,.087,.082),(hx,0,hz+.031,.1,.088),
            (hx,0,hz+.075,.093,.081),(hx,0,hz+.102,.067,.064)])
    b.egg(m['black'],(hx-.046,0,hz+.012),.071,.086,.095)
    if pose=='survey':
        b.egg(m['black'],(hx-.08,0,hz+.007),.071,.075,.09)
    b.egg(m['skin'],(hx+.092,0,hz-.019),.022,.018,.025,10)
    b.beam(m['lip'],(hx+.096,-.019,hz-.059),(hx+.096,.019,hz-.059),.004)
    for s in (-1,1):
        b.egg(m['skin'],(hx-.013,s*.083,hz-.011),.021,.015,.034,10)
        b.egg(m['glass'],(hx+.089,s*.036,hz+.004),.015,.039,.022)
        b.bent(m['black'],[(hx-.025,s*.086,hz+.015),(hx+.067,s*.076,hz+.014),
                          (hx+.095,s*.047,hz+.018),(hx+.099,0,hz+.015)],.006)
        b.bent(dark,[(hx-.017,s*.097,hz+.061),(hx+.008,s*.083,hz-.043),
                     (hx+.046,s*.057,hz-.093),(hx+.058,0,hz-.108)],.006)
    b.oval(hard,[(hx+.024,0,hz+.044,.155,.119),(hx+.022,0,hz+.054,.156,.122),
                 (hx,0,hz+.061,.132,.114),(hx,0,hz+.104,.123,.11),
                 (hx,0,hz+.138,.101,.092),(hx,0,hz+.161,.066,.061),(hx,0,hz+.169,.028,.029)],20)
    for s in (-1,0,1):
        b.bent(hard,[(hx+dx,s*.034,hz+h-.007*abs(s))
                 for dx,h in ((-.112,.108),(-.087,.147),(-.046,.164),(0,.17),
                              (.043,.164),(.087,.147),(.113,.108))],.0065)
    if pose=='tablet':
        b.xz(m['black'],[(.205,1.119),(.363,1.225),(.377,1.203),(.216,1.101)],-.141,.141)
        b.xz(m['display'],[(.219,1.13),(.351,1.219),(.354,1.216),(.223,1.125)],-.121,.121)
    if pose=='radio':
        b.box(m['black'],(.166,-.102,1.511),(.045,.062,.136))
        b.tube(m['black'],(.167,-.122,1.57),(.17,-.12,1.678),.006,8)
        b.box(m['yellow'],(.19,-.104,1.531),(.006,.041,.012))
    for s in (-1,1):
        shoulder=Vector((lean-.01,.226*s,1.374))
        elbow=(.02,s*.283,1.076)
        hand=(.099,s*.248,.833)
        if pose=='survey':
            elbow=(.235,s*.273,1.18)
            hand=(.418,s*.123,1.416 if s<0 else 1.469)
        elif pose=='radio' and s<0:
            elbow=(.244,-.278,1.228)
            hand=(.189,-.139,1.486)
        elif pose=='tablet':
            elbow=(.054,s*.264,1.08)
            hand=(.286,s*.139,1.154)
        elif pose=='point' and s>0:
            elbow=(.283,.261,1.347)
            hand=(.55,.203,1.406)
        elbow=Vector(elbow)
        hand=Vector(hand)
        b.egg(cloth,shoulder,.095,.084,.093)
        def sleeve(a,z,start,end):
            # Soft folds above the elbow and at the cuffs.
            d=(z-a).normalized()
            u=d.orthogonal().normalized()
            v=d.cross(u)
            rings=[]
            for w,extra in [(0,0),(.35,0),(.524,.003),(.622,-.003),(.697,.002),
                            (.742,-.003),(.819,.004),(.871,-.002),(.94,.001),(1,0)]:
                r=start+(end-start)*w+extra
                rings.append([tuple(a.lerp(z,w)+(u*cos(i*TAU/16)+v*sin(i*TAU/16))*r) for i in range(16)])
            k=len(b.f)+2
            b.loft(cloth,rings)
            if start>.08:
                for ix in range(k+16,k+32):
                    b.ids[ix]=b.ms[ref]
        sleeve(shoulder,elbow,.09,.071)

        b.egg(cloth,elbow,.075,.075,.079)
        sleeve(elbow,elbow.lerp(hand,.9),.072,.05)
        b.tube(dark,elbow.lerp(hand,.809),elbow.lerp(hand,.937),.055,14,.049)
        b.egg(m['glove'],hand,.044,.037,.061)
        b.egg(m['glove'],hand+Vector((.025,-.025*s,.026)),.023,.022,.036)
        if pose=='point' and s>0:b.tube(m['glove'],hand,(.67,.206,1.435),.018,10,.012)
    return b


def wheel(b,x,s):
    m=b.m
    # Cross section of rubber tread and sidewall about the Y axle.
    rings=[]
    for r,offset in ((.198,-.097),(.262,-.106),(.309,-.085),(.321,-.065),
                     (.321,.065),(.309,.085),(.262,.106),(.198,.097)):
        rings.append([(x+r*cos(TAU*i/40),.704*s+offset,.321-r*sin(TAU*i/40)) for i in range(40)])
    b.loft(m['rubber'],rings)
    for i in range(38):
        a=TAU*(i+.5)/38
        if sin(a)<.92:
            for t in (-1,1):
                b.beam(m['rubber'],(x+.32*cos(a),s*.704+.023*t,.321-.32*sin(a)),
                       (x+.319*cos(a+.032),s*.704+.068*t,.321-.319*sin(a+.032)),.028,.007)
    def disc(k,y0,y1,r,dx=0,dz=0,n=28):
        b.tube(m[k],(x+dx,s*y0,.321+dz),(x+dx,s*y1,.321+dz),r,n)
    disc('gun',.795,.817,.205)
    disc('steel',.816,.820,.191)
    disc('gun',.819,.829,.122)
    disc('steel',.828,.864,.072)
    for j in range(8):
        co,si=cos(TAU*j/8),sin(TAU*j/8)
        disc('rubber',.819,.822,.028,co*.148,si*.148,12)
        disc('steel',.828,.847,.011,co*.093,si*.093,6)
    pts=[(x+.398*cos(pi*i/20),s*.811,.313+.398*sin(pi*i/20)) for i in range(21)]
    b.bent(m['slate'],pts,.024)
    b.box(m['rubber'],(x-.393,s*.71,.226),(.036,.216,.247))


def van(m,service=False):
    """Two variants of a cab-over light truck, with symmetric wheel clearances."""
    b=Part(m)
    paint=m['orange' if service else 'body']
    trim=m['black']
    stripe=m['ref' if service else 'stripe']
    steel=m['steel']
    b.box(trim,(0,0,.476),(4.37,1.061,.32))
    b.box(m['gun'],(-.385,.562,.457),(.755,.332,.314))
    for x in (-1.42,1.428):
        b.tube(trim,(x,-.71,.321),(x,.71,.321),.074,14)
        for s in (-1,1):wheel(b,x,s)
    # Rounded cab, windscreen and roof.
    b.rounded(paint,[(.725,.478,2.261,.781,.09),(.762,.454,2.304,.826,.115),
                     (1.178,.454,2.321,.826,.115),(1.275,.454,2.275,.824,.117),
                     (1.986,.454,1.865,.779,.117),(2.043,.476,1.805,.77,.151),
                     (2.071,.527,1.73,.723,.155),(2.084,.66,1.664,.663,.16)])
    b.rounded(m['slate'],[(.278,1.901,2.357,.767,.086),(.341,1.886,2.389,.826,.094),
                          (.542,1.873,2.374,.825,.081),(.581,1.874,2.341,.779,.074)])
    b.rounded(paint,[(.566,1.864,2.302,.804,.077),(.759,1.867,2.308,.815,.08)])
    b.rounded(paint,[(.409,.48,.958,.783,.051),(.744,.467,.987,.811,.06)])
    for s in (-1,1):
        b.box(m['slate'],(.754,s*.816,.459),(.535,.112,.09))
        b.box(steel,(.76,s*.843,.51),(.47,.084,.022))
        for x in (.87,1.02,1.465,1.61):b.box(paint,(x,s*.283,2.083),(.055,.541,.021))
        for j,(x0,x1) in enumerate(((.558,.732),(.765,2.132))):
            # Tapered windows follow the cab skin.
            def glass(m,d,u):
                corners=((x0+u,1.305+u),(x1-u,1.305+u),
                         (x1-j*.37-u,1.925-u),(x0+u,1.925-u))
                points=[(x,s*(.824-.063*(z-1.275)+d),z) for x,z in corners]
                b.profile(m,points,(0,s*.009,0))
            glass(trim,.006,0)
            glass(m['tint'],.016,.026)
        for x in (.543,2.112):b.box(m['slate'],(x,s*.827,1.013),(.006,.005,.509))
        b.box(stripe,(1.337,s*.827,.948),(1.692,.007,.097))
        b.box(m['yellow'],(1.337,s*.827,.864),(1.69,.007,.024))
        b.box(trim,(.827,s*.843,1.179),(.201,.043,.055))
        b.box(steel,(.835,s*.865,1.188),(.164,.018,.017))
        b.box(m['flash'],(2.113,s*.828,1.073),(.088,.016,.04))
        b.bent(trim,[(2.103,s*.817,1.339),(2.147,s*1.002,1.328),
                     (2.156,s*1.047,1.422),(2.157,s*1.047,1.652)],.024)
        b.box(m['slate'],(2.133,s*1.021,1.561),(.097,.146,.259))
        b.box(trim,(2.174,s*1.021,1.561),(.031,.128,.214))
        b.box(paint,(2.182,s*1.021,1.599),(.032,.126,.132))
        b.box(m['flash'],(2.186,s*1.021,1.487),(.016,.107,.012))
        b.box(m['glass'],(2.081,s*1.021,1.56),(.012,.125,.232))
        b.box(trim,(2.312,s*.615,.823),(.042,.328,.324))
        b.box(m['lamp'],(2.336,s*.59,.848),(.023,.251,.232))
        for z in (.795,.905):
            b.tube(m['gun'],(2.34,s*.592,z),(2.351,s*.592,z),.054,24)
            b.tube(m['ref'],(2.35,s*.592,z),(2.354,s*.592,z),.045,24)
            b.tube(m['lamp'],(2.354,s*.592,z),(2.358,s*.592,z),.03,20)
        for k in range(7):
            b.box(m['gun'],(2.352,s*.688,.749+.035*k),(.014,.018,.007))
        b.box(m['flash'],(2.337,s*.743,.852),(.022,.049,.234))
        b.box(trim,(2.388,s*.61,.426),(.015,.254,.109))
        b.box(m['lamp'],(2.401,s*.631,.423),(.011,.131,.068))
        # Elbowed wiper blade.
        b.bent(trim,[(2.28,s*.367,1.297),(2.253,s*.353-.114,1.381),
                    (2.233,s*.353-.27,1.408)],.01)
        b.beam(trim,(2.255,s*.353-.304,1.363),(2.201,s*.353+.213,1.459),.016)
    for mat,d,u in ((trim,.009,0),(m['tint'],.019,.03)):
        b.profile(mat,[(2.275+d-.577*(z-1.275),y,z)
                  for y,z in [(-.708+u,1.287+u),(.708-u,1.287+u),(.67-u,1.953-u),(-.67+u,1.953-u)]],
                  (.008,0,0))
    b.box(trim,(2.327,0,.792),(.022,.877,.33))
    for i in range(5):b.box(m['gun'],(2.346,0,.658+i*.067),(.022,.856,.023))
    b.box(steel,(2.365,0,.799),(.038,.158,.072))
    for y in (-.18,.18):
        for x,sig in ((2.422,1),(-2.417,-1)):
            b.tube(m['steel'],(x-sig*.004,y,.47 if sig>0 else .614),
                   (x+sig*.004,y,.47 if sig>0 else .614),.005,8)
    b.box(stripe,(2.321,0,1.073),(.015,1.409,.049))
    b.box(trim,(2.386,0,.42),(.022,.737,.151))
    b.box(m['plate'],(2.407,0,.419),(.027,.425,.132))
    # Small silver fasteners across the mouldings, no invented vehicle number.
    for i in (-1,1):
        for y in (-.18,.18):
            z=.371 if i>0 else .519
            x=2.419 if i>0 else -2.414
            b.tube(m['steel'],(x,y,z),(x+.005*i,y,z),.007,8)
    # Roof rack and warning lenses. No invented logos or readable registration.
    for y in (-.513,.513):
        b.box(trim,(1.243,y,2.105),(.195,.122,.068))
    b.box(trim,(1.243,0,2.151),(.204,1.211,.045))
    for j in range(12):
        b.box(m['flash'] if j not in (5,6) else m['ref'],
              (1.243,(j-5.5)*.099,2.216),(.177,.097,.094))
    b.box(m['gun'],(1.243,0,2.269),(.182,1.191,.012))
    b.box(m['gun'],(-.988,0,.782),(2.735,1.748,.129))
    b.box(m['slate'],(-2.352,0,.563),(.104,1.684,.22))
    b.box(m['plate'],(-2.409,0,.568),(.014,.426,.132))
    for s in (-1,1):
        b.box(m['rear'],(-2.416,s*.593,.564),(.047,.326,.127))
        b.box(m['flash'],(-2.442,s*.69,.565),(.016,.088,.113))
        b.box(m['lamp'],(-2.442,s*.502,.564),(.016,.072,.111))
        b.box(m['slate'],(-.071,s*.717,.504),(.689,.131,.315))
        for x in [-2.203,-1.017,.261]:b.box(m['flash'],(x,s*.877,.78),(.092,.017,.048))
    if service:
        b.rounded(paint,[(.84,-2.365,.392,.88,.048),(2.151,-2.365,.392,.88,.048),
                        (2.204,-2.323,.359,.824,.056)])
        b.box(m['gun'],(-2.372,0,1.516),(.016,1.527,1.237))
        for i in range(16):b.box(steel,(-2.386,0,.968+i*.074),(.012,1.485,.069))
        b.box(trim,(-2.399,0,1.011),(.021,.344,.057))
        for s in (-1,1):
            for x in (-1.63,-.33):
                b.box(m['gun'],(x,s*.892,1.583),(1.176,.024,1.066))
                for j in range(13):b.box(steel,(x,s*.904,1.121+j*.077),(1.133,.022,.072))
                b.box(trim,(x,s*.926,1.15),(.284,.04,.043))
            for j in range(8):b.box(m['ref'],(-2.189+j*.347,s*.884,.944),(.211,.014,.06))
            b.box(m['gun'],(-1.01,s*.533,2.245),(2.582,.04,.094))
            b.box(steel,(-1.009,s*.265,2.327),(2.845,.053,.082))
        for i in range(10):
            b.tube(steel,(-2.332+i*.298,-.267,2.326),(-2.332+i*.298,.267,2.326),.023)
        for x in (-2.024,-.247):b.box(trim,(x,0,2.369),(.038,.67,.018))
    else:
        b.box(m['slate'],(-1.,0,.843),(2.678,1.694,.042))
        b.box(paint,(.367,0,1.316),(.062,1.739,.951))
        for s in (-1,1):
            b.box(paint,(-.994,s*.851,1.069),(2.72,.056,.459))
            for h in (.899,1.135,1.274):b.box(paint,(-.994,s*.882,h),(2.717,.025,.035))
            b.box(stripe,(-.994,s*.884,.995),(2.691,.017,.077))
            for x in (-2.289,-1.008,.292):
                b.box(m['gun'],(x,s*.898,1.071),(.046,.039,.461))
                b.box(trim,(x,s*.924,1.212),(.072,.017,.041))
        b.box(paint,(-2.337,0,1.068),(.069,1.727,.461))
        b.box(stripe,(-2.376,0,.995),(.018,1.664,.082))
        for y in (-.671,-.31,.074,.431,.692):
            b.box(m['red'],(-2.377,y,1.181),(.018,.155,.059))
        # Tool chests and folded trestles secured behind the headboard.
        for x,paint in ((-.062,m['cyan']),(-.73,m['orange'])):
            b.box(paint,(x,0,1.118),(.602,1.372,.506))
            b.box(trim,(x,0,1.358),(.616,1.382,.057))
            b.box(paint,(x,0,1.397),(.615,1.373,.057))
        for s in (-1,1):
            b.box(trim,(-.412,s*.489,1.431),(1.344,.046,.014))
            b.box(trim,(-1.079,s*.489,1.146),(.021,.046,.568))
            for j in range(4):
                b.box(m['yellow'],(-1.67,s*.308,.89+j*.052),(.985,.045,.052))
                for dx in (-.392,.392):
                    b.box(steel,(-1.67+dx,0,.89+j*.052),(.042,.607,.046))
    return b


def instrument(m):
    b=Part(m)
    for i in range(3):
        a=i*TAU/3
        d=Vector((cos(a),sin(a),0))
        t=Vector((-sin(a),cos(a),0))
        bottom=d*.448
        pivot=d*.071+Vector((0,0,1.315))
        b.tube(m['black'],bottom,bottom+Vector((0,0,.013)),.022,12)
        b.tube(m['gun'],bottom.lerp(pivot,.006),bottom.lerp(pivot,.121),.009,10,.026)
        b.beam(m['steel'],bottom.lerp(pivot,.098),bottom.lerp(pivot,.829),.04,.035)
        for j in (-1,1):
            b.beam(m['yellow'],bottom.lerp(pivot,.35)+j*.032*t,pivot+j*.032*t,.024,.028)
        for k in (.385,.581,.962):
            b.beam(m['black'],bottom.lerp(pivot,k)-.056*t,bottom.lerp(pivot,k)+.056*t,.041,.055)
        b.tube(m['steel'],pivot-.049*t,pivot+.049*t,.019)
    for z,h,r,key in ((1.284,.057,.107,'slate'),(1.338,.039,.069,'steel'),
                      (1.379,.027,.089,'black'),(1.406,.051,.088,'teal')):
        b.tube(m[key],(0,0,z),(0,0,z+h),r,24)
    for s in (-1,1):
        b.box(m['teal'],(0,s*.078,1.536),(.127,.041,.202))
        b.tube(m['slate'],(0,s*.093,1.581),(0,s*.118,1.581),.037,20)
        b.box(m['white'],(0,s*.078,1.638),(.116,.045,.04))
    b.box(m['teal'],(0,0,1.666),(.079,.194,.024))
    b.tube(m['white'],(-.094,0,1.597),(.111,0,1.597),.055,20)
    b.tube(m['black'],(-.162,0,1.597),(-.089,0,1.597),.03,16)
    b.tube(m['black'],(.109,0,1.597),(.148,0,1.597),.057,16)
    b.tube(m['lens'],(.146,0,1.597),(.151,0,1.597),.047,16)
    b.box(m['slate'],(-.109,0,1.464),(.045,.177,.107))
    b.box(m['display'],(-.135,0,1.478),(.009,.135,.053))
    for i in range(6):b.box(m['ref'],(-.135,-.059+i*.024,1.434),(.012,.017,.012))
    return b


def case(m,colour):
    b=Part(m)
    b.box(m['black'],(0,0,.029),(.471,.308,.058))
    b.box(m[colour],(0,0,.153),(.462,.294,.261))
    b.box(m['black'],(0,0,.244),(.475,.311,.029))
    b.box(m[colour],(0,0,.297),(.475,.309,.075))
    for x in (-.154,.154):
        b.box(m['steel'],(x,-.159,.237),(.049,.022,.088))
        for s in (-1,1):b.box(m['black'],(x,s*.152,.119),(.018,.015,.174))
    for x in (-.071,.071):b.box(m['slate'],(x,0,.358),(.025,.031,.071))
    b.box(m['black'],(0,0,.395),(.166,.036,.03))
    return b


def cone(m):
    b=Part(m)
    b.box(m['rubber'],(0,0,.023),(.351,.351,.046))
    b.tube(m['slate'],(0,0,.046),(0,0,.071),.157,24)
    for i,(z,h) in enumerate(zip((.069,.216,.307,.414,.504),(.216,.307,.414,.504,.616))):
        b.tube(m['ref' if i%2 else 'signal'],(0,0,z),(0,0,h),.149-.188*z,24,.149-.188*h)
    b.tube(m['black'],(0,0,.615),(0,0,.617),.026,16)
    return b


def apply(scene):
    if LABEL in scene.collection.children:
        return scene.collection.children[LABEL]
    root=bpy.data.collections.new(LABEL)
    scene.collection.children.link(root)
    root['说明']='依闸顶路面标高布置的静态演示，非实测人员与车辆记录'
    def team(name):
        group=bpy.data.collections.new(name)
        root.children.link(group)
        return group
    m=palette()
    a=team('运维 A ｜中墩测量')
    b=team('运维 B ｜左岸检修')
    c=team('运维 C ｜临闸瞭望')
    van(m).mount(a,'轻型工程货车及周转箱',-61,16.99,180,bevel=.009)
    instrument(m).mount(a,'三脚架与全站仪',-56,18.052,90,bevel=.002)
    worker(m,'survey','amber','yellow','navy').mount(a,'观测员',-56,17.55,90)
    worker(m,'tablet','lime','white','blue').mount(a,'记录员',-54.942,17.307,144,.951)
    case(m,'yellow').mount(a,'仪器箱',-56.78,17.934,-14,bevel=.016)
    van(m,True).mount(b,'应急检修车及伸缩梯',78.5,57.28,0,bevel=.009)
    worker(m,'radio','amber','white','blue').mount(b,'对讲联络',74.837,56.28,-117,.986)
    worker(m,'point','lime','yellow','navy').mount(b,'指向观察',73.803,56.075,-66,1.021)
    case(m,'cyan').mount(b,'检修箱',75.339,57.006,9,bevel=.016)
    worker(m,'radio','lime','red','navy').mount(c,'中墩瞭望',25.619,18.487,76,.977)
    for group,points in ((a,[(-65.25,16.524),(-64.251,18.051),(-57.583,16.305),
                            (-53.831,16.354),(-53.064,17.778)]),
                         (b,[(82.211,57.423),(81.651,56.474),(75.3,58.029),
                             (72.565,57.933),(71.987,56.543)])):
        for i,(x,y) in enumerate(points):
            cone(m).mount(group,'反光路锥 %02d'%(i+1),x,y,7*i-11,bevel=.005)
    return root
