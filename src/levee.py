"""Left road above the spill channel. Visible details are illustrative.
K029 is read from a roadside photograph. Its local coordinate is estimated.
"""
from palette import *
from detail import mesh_text,to_mesh

def pennants(b,x,y,z):
    scarlet=bpy.data.materials.get('灯旗 · 朱红') or mat('灯旗 · 朱红','c31420',.79,0,4.,.002,'ae1521')
    yellow=bpy.data.materials.get('灯旗 · 金黄') or mat('灯旗 · 金黄','ffc337',.56)
    for d in (-1,1):
        for h in (-.549,.549):b.tube(steel,(x,y,z+h),(x,y+.836*d,z+h),.022,8)
        y0=y+d*.447
        b.box(scarlet,(x,y0,z),(.021,.722,1.08))
        for side in (1,-1):
            for u,v,r in ((5,5,3),(10,2,1),(12,4,1),(12,7,1),(10,9,1)):
                a=pi/2 if u==5 else atan2(u-5,side*(5-v))
                points=[(x+side*.012,y0+side*.036*(v-10),z+.036*(15-u))]
                for j in range(10):
                    t=a+j*pi/5;k=.036*r*(1 if j%2==0 else .382)
                    points.append((x+side*.012,points[0][1]+k*cos(t),points[0][2]+k*sin(t)))
                b.add(yellow,points,[(0,j+1,(j+1)%10+1) for j in range(10)])

def rim(grade,terrain):
    path='07 引航与泄水建筑/左岸辅路'
    cut=batch(path,'中间渠道 · 辅路挡墙及干砌排水层')
    verge=batch(path,'中间渠道 · 挡车墙与草坡')
    std=batch(path,'左岸辅路 · 白色灯杆及灯旗')
    km=batch(path,'左岸辅路 · 标石及基座')
    soil=mat('左岸辅路 · 枯草与裸土','948147',.92,0,.48,.093,'5a5628')
    grass1=mat('左岸辅路 · 早熟禾','656130',.95,0,.623,.07,'473b1a')
    cement=mat('左岸辅路 · 旧路沿','cac3ad',.92,0,.547,.037,'8f8873')
    rust=mat('左岸辅路 · 桩号漆','832022',.63)
    rng=random.Random(852)
    def pts(x):
        h=grade(x,1)+.02
        return [(x,209.68,61.81),(x,210.26,62.11),(x,210.38,62.22),(x,210.93,62.22),
                (x,211.15,62.11),(x,211.25,62.53),(x,212.30,h-1.22),
                (x,212.68,h-.92),(x,216.12,h-.29),(x,216.48,h-.18),(x,217.32,h-.16),
                (x,217.81,h),(x,218.43,h)]
    old=None
    for j in range(352):
        x=-161.+j
        row=pts(x)
        if old:
            for k,m in enumerate((earth,deep,deep,wet,wet,conc,pavement,soil,light,grass1,soil,earth)):
                cut.add(m,[old[k],row[k],row[k+1],old[k+1]],[(0,1,2),(0,2,3)])
            for k in (1,3,6):
                cut.beam(joint,old[k],row[k],.078,.073)
            if j%6==0:cut.beam(joint,row[5],row[6],.041,.071)
        old=row
    # The maintenance lane reaches the outer road at the top of a drop
    # to the intake wing wall. Close the edge under the gate wheels,
    # add a solid shoulder, and keep the vehicle path clear between returns.
    cut.block(conc,-197.76,-195.,207.94,218.15,58.,73.456)
    cut.block(pavement,-197.62,-195.62,208.01,218.17,73.41,73.509)
    cut.block(conc,-195.1,-161.,217.44,218.24,60.2,73.416)
    cut.block(pavement,-191.94,-161.,217.48,218.28,73.39,73.489)
    for d in (-1.,1.):
        k=-193.805+d*1.88
        # Contrasting edge strips flare into the through road.
        x0=k+d*.315
        cut.xy(pavement,[(k,216.88),(x0,216.88),(x0+d*1.74,219.81),(k,219.81)],73.395,73.502)
        cut.xy(tarmac,[(k,216.86),(k+d*.15,216.86),(k+d*1.69,219.69),(k,219.69)],73.497,73.524)
    cut.block(tarmac,-195.69,-191.92,218.34,219.77,73.425,73.536)
    rails(verge,(-197.196,208.48),(-197.196,216.925),73.509,1.12,steel,1.73)
    rails(verge,(-197.196,208.48),(-195.78,208.48),73.509,1.12,steel,1.73)
    def face_y(x):return 218 if x>=-204 else 218-(218-(208+.23333333*(x+198)+4))*min(1.,(-204-x)/28.)
    def curb(x):
        h=grade(x,1)+.07
        return [(x,y+face_y(x),h+z) for y,z in [(-.50,-.3),(-.45,.82),(-.15,.82),(.03,.34),(.27,.064),(.27,-.41)]]
    for a,d in [(-191,190),(-234,-197)]:
        for x in range(a,d):
            if x<-196:
                def seal(x):
                    y=face_y(x); h=grade(x,1)+.045
                    return [(x,y-1.15,65.8),(x,y-1.15,h),(x,y+.48,h),(x,y+.48,65.8)]
                verge.segment(conc,seal(x)[::-1],seal(x+1)[::-1])
            verge.segment(cement,curb(x)[::-1],curb(x+1)[::-1])
            if x%6==0:
                verge.beam(deep,curb(x)[1],curb(x)[2],.029,.034)
                verge.beam(joint,curb(x)[2],curb(x)[3],.034,.046)
    from weather import slope
    slope(soil,['86613a','6f592b','545221','453e19','847735'],.36,.053)
    slope(grass1,['81612b','655326','4d5521','434920','6b6d29'],.28,.085)
    for x in (-182,-152,-122,-92,-62,-32,-2,28,58,88,118,148,178):
        y=217.172;z=grade(x,1)
        std.box(light,(x,y,z+.153),(.55,.45,.54))
        std.tube(ivory,(x,y,z+.356),(x,y,z+7.762),.103,14,.056)
        for k in range(3):
            std.tube(red if k%2==0 else ivory,(x,y,z+.422+k*.22),(x,y,z+.642+k*.22),.143,10)
        std.tube(ivory,(x,y,z+7.60),(x,y+.41,z+7.926),.054,8)
        std.tube(ivory,(x,y+.41,z+7.926),(x,y+2.184,z+8.346),.052,8)
        std.tube(zinc,(x,y,z+7.178),(x,y+.91,z+8.048),.024,8)
        std.box(steel,(x,y+2.45,z+8.34),(.287,.97,.124))
        std.box(ivory,(x,y+2.45,z+8.25),(.238,.91,.067))
        pennants(std,x,y,z+4.785)
    x=-91.9;y=215.976;z=grade(x,1)-.363
    km.box(deep,(x,y,z+.14),(.715,1.19,.476))
    km.yz(light,[(y-.354,z+.379),(y+.354,z+.379),(y+.354,z+1.57),(y+.245,z+1.72),
              (y-.241,z+1.72),(y-.354,z+1.57)],x-.139,x+.139)
    fp=next((p for p in (os.getenv('MADAO_FONT',''),'C:/Windows/Fonts/simhei.ttf','C:/Windows/Fonts/msyh.ttc')
             if os.path.isfile(p)),None)
    if fp:
        texts=[];f=bpy.data.fonts.load(fp)
        r=Vector((-1,0,0)).to_track_quat('Z','Y')
        for name,d,sz in [('PLYH',1.54,.114),('K029',1.248,.255),('平陆运河',.98,.144)]:
            texts.append(mesh_text(coll(path),name,(x-.143,y,z+d),r,sz,rust,f,.003))
        # The distant sign is also visible from the bridge. Its position
        # follows the hillside in W and D3; individual stations are estimates.
        hill='10 远山与近岸工程边坡/坡面标识'
        posts=batch(hill,'坡面标识 · 支撑与地脚')
        paint=mat('坡面标识 · 土黄','f4b839',.57,.1)
        for j,letter in enumerate('解放思想创新求变向海图强开放发展'):
            x=-414.-j*6.88-(j//4)*5.12
            y=-238.7+.036*(x+445)
            z=terrain(x,y)
            norm=Vector((.04,1.,.33)).normalized()
            q=norm.to_track_quat('Z','Y')
            center=Vector((x,y,max(137.18+.021*(x+460),z+2.72)))
            for u in (-1.62,1.62):
                a=center+q@Vector((u,-1.67,-.237))
                c=center+q@Vector((u,1.67,-.237))
                foot=a.x,a.y,terrain(a.x,a.y)-.22
                posts.beam(steel,foot,c,.148)
                posts.beam(steel,a,(c.x,c.y-2.6,terrain(c.x,c.y-2.6)-.17),.116)
            for v in (-1.67,1.67):
                posts.beam(steel,center+q@Vector((-1.97,v,-.192)),center+q@Vector((1.97,v,-.192)),.147)
            texts.append(mesh_text(coll(hill),letter,center,q,5.68,paint,f,.16))
        to_mesh(texts)
        if not f.users:bpy.data.fonts.remove(f)
    scene['标石']='左岸照片可辨 K029 字样。模型中标石仅作外观参照，不用于里程换算。'
