"""Visual navigation markers following the public Madao layout (attachment 1).
Coordinates and dimensions are representative. Not navigation data. The layout
does not specify individual berth numbering: each side counts out from the lock.
"""
from palette import *
from detail import mesh_text, to_mesh

PATH='13 助航与交通标牌 · 示意'


def add_markers():
    """After channels(), spill() and signs(), before flush(). Do not repeat the 68 chamber signs."""
    letters=[]
    signs=coll(PATH+'/实体字')
    berth=batch(PATH,'靠船墩 · 编号牌包边与托座')
    boards=batch(PATH,'桥名牌、线闸编号和停泊区')
    poles=batch(PATH,'界限标 · 斜纹柱与菱形顶标')
    sluice=batch(PATH,'节制闸标 · 圆形顶标')
    blue=mat('交通标牌 · 蓝色底板','154578',.44,.16)
    redlamp=mat('界限标 · 红色透镜','EC2014',.22,.12)
    bs=next(n for n in redlamp.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    bs.inputs['Emission Color'].default_value=linear('FF2D18')
    bs.inputs['Emission Strength'].default_value=1.3
    path=next((p for p in (os.getenv('MADAO_FONT',''),'C:/Windows/Fonts/simhei.ttf',
                           'C:/Windows/Fonts/msyh.ttc') if os.path.isfile(p)),None)
    font=bpy.data.fonts.load(path) if path else None

    def word(s,p,normal,sz):
        if not font and not s.isascii():
            raise FileNotFoundError('Chinese vector labels require MADAO_FONT.')
        q=Vector(normal).to_track_quat('Z','Y')
        letters.append(mesh_text(signs,s,p,q,sz,ivory,font if not s.isascii() else None,.009))

    def board(x,y,z,d,L,W,s,size):
        boards.box(strut,(x,y,z),(.136,L,W))
        boards.box(ivory,(x+d*.084,y,z),(.042,L-.053,W-.054))
        boards.box(blue,(x+d*.124,y,z),(.042,L-.195,W-.185))
        word(s,(x+d*.159,y,z),(d,0,0),size)

    def stripes(b,x,y,z,ht,r,col):
        # Slanted paint bands on a slender cylindrical sleeve.
        count=14
        for i in range(8):
            rows=[]
            for k in (i,i+1):
                for j in range(count):
                    a=2*pi*j/count
                    q=.16*sin(a) if k not in (0,8) else 0.
                    rows.append((x+r*cos(a),y+r*sin(a),z+ht*k/8+q))
            b.add(ivory if i%2 else col,rows,[(j,(j+1)%count,count+(j+1)%count,count+j)
                                             for j in range(count)])

    def diamond(x,y,h,cap=False):
        # Four approach markers reuse the existing concrete toe and pole.
        if not cap:
            poles.box(light,(x,y,h+.17),(1.03,1.01,.34))
            poles.tube(steel,(x,y,h+.34),(x,y,h+.46),.39,12)
            poles.tube(zinc,(x,y,h+.45),(x,y,h+5.71),.135,12)
        stripes(poles,x,y,h+.50,3.83,.224 if cap else .172,black)
        z=h+4.69
        for k in (-1,1):
            a=x+.257*k if cap else x+.16*k
            if not cap:
                poles.box(steel,(a-.043*k,y,z),(.143,.32,1.14))
            poles.yz(black,[(y-.99,z),(y,z-1.),(y+.99,z),(y,z+1.)],a,a+.064*k)
            for j in (-1,1):
                poles.yz(ivory,[(y-.748,z+.096*j),(y+.748,z+.096*j),(y,z+.859*j)],
                         a+.064*k,a+.081*k)
        poles.tube(steel,(x,y,h+5.53),(x,y,h+5.81),.186,12)
        poles.tube(redlamp,(x,y,h+5.81),(x,y,h+6.11),.136,12)
        poles.tube(grille,(x,y,h+6.11),(x,y,h+6.17),.156,12)

    def pier_label(old,x,y,h,s,i):
        # _berth builds one blue substrate at h-1.11. Move its eight original
        # corners on ladder stations only; do not obstruct the maintenance rungs.
        a=x; z=h-1.11; front=83.15
        if i%3==0:
            a=x+1.32
            z=h-.88
            front=82.867
            if old:
                corners=[k for k,(u,v,w) in enumerate(old.v)
                        if abs(abs(u-x)-.605)<1e-4 and abs(abs(v-y)-.06)<1e-4
                        and abs(abs(w-h+1.11)-.44)<1e-4]
                if len(corners)!=8:
                    raise ValueError('Unexpected berth plate layout at %s'%x)
                for k in corners:
                    u,v,w=old.v[k]
                    old.v[k]=(u+1.32,v+s*(front-83.15),w+.23)
        if not old:
            berth.box(panel,(a,s*(front+.06),z),(1.21,.12,.88))
        for k in (-1,1):
            y2=83.54
            berth.box(grille,(a+k*.467,s*(front+.114+y2)*.5,z+.087),(.081,y2-front-.114,.328))
            berth.box(ivory,(a,s*(front-.012),z+k*.406),(1.18,.028,.035))
            berth.box(ivory,(a+k*.578,s*(front-.012),z),(.035,.028,.818))
        word('%02d'%(i+1),(a,s*(front-.035),z),(0,-s,0),.843)

    for up,p,d,h in [(True,-381.,-1,66.8),(False,373.,1,39.5)]:
        path='07 引航与泄水建筑/'+('上游引航道' if up else '下游引航道')
        old=groups.get((path,'橡胶护舷、系缆桩和工作梯',0))
        post=groups.get((path,'靠泊段检修栈桥与高杆灯',0))
        # Refinish the original position lights on the two berth-end posts.
        if post:
            lens=post.ms.setdefault(redlamp,len(post.ms))
            for i,k in enumerate(post.ids):
                if k in (post.ms.get(red),post.ms.get(hedge)):
                    post.ids[i]=lens
        for s in (-1,1):
            for i in range(13):
                pier_label(old,p+d*(2+i*25),s*83.21,h,s,i)
            # Limit markers 3, 4 and 13, 14 share the turning point.
            diamond(p-d*2.4,s*84.64,h,True)
            # Four berth-area markers, near the outer landings of the trestles.
            x=p+d*296.8;y=s*84.72
            boards.box(light,(x,y,h+.19),(.97,.95,.38))
            boards.tube(zinc,(x,y,h+.38),(x,y,h+4.22),.122,10)
            for off in (-.39,.39):
                boards.box(grille,(x+.158*d,y,h+3.91+off),(.16,2.62,.099))
            board(x+.289*d,y,h+3.91,d,3.35,1.49,'停泊区',.99)
            # 5–12 flank the two lock entrances. The notice fixes the count
            # of lock-number plates, not the graphics or their exact elevations.
            for edge in (18.14,55.86):
                u=-149.2 if up else 149.2
                v=s*edge
                diamond(u,v,66.8)
                for dh in (-.44,.44):
                    boards.box(zinc,(u+.198*d,v,69.68+dh),(.176,2.53,.094))
                board(u+d*.337,v,69.68,d,3.03,1.25,'一线闸' if s>0 else '二线闸',.96)

    # One bridge name board on the downstream fascia, not one per span.
    for y in (-4.1,-1.28,1.28,4.1):
        boards.box(steel,(215.117,y,68.698),(.339,.177,1.50))
    board(215.343,0,68.744,1,10.88,1.86,'马道枢纽大桥',1.52)

    # Nos. 2 and 15 on the ends of the islands at the emergency sluice.
    # The downstream post stands on the shoulder inside the island crown.
    for x,h,d,yy in [(-230.,66.8,-1,164.),(378.,40.33,1,128.4)]:
        if d>0:sluice.block(light,x-.72,x+.72,yy-.72,yy+.72,39.90,h)
        sluice.tube(steel,(x,yy,h),(x,yy,h+.37),.34,12)
        sluice.tube(zinc,(x,yy,h+.34),(x,yy,h+3.36),.102,10)
        stripes(sluice,x,yy,h+.367,2.397,.123,red)
        for k in (-1,1):
            a=x+.158*k
            sluice.tube(signal,(a,yy,h+3.19),(a+k*.073,yy,h+3.19),.844,32)
            sluice.tube(ivory,(a+k*.073,yy,h+3.19),(a+k*.095,yy,h+3.19),.674,32)
            sluice.beam(signal,(a+k*.109,yy-.49,h+3.659),(a+k*.109,yy+.49,h+2.721),.217,.161)
        sluice.tube(steel,(x,yy,h+3.38),(x,yy,h+4.1),.094,10)
        sluice.tube(redlamp,(x,yy,h+4.1),(x,yy,h+4.41),.136,12)
        sluice.tube(grille,(x,yy,h+4.41),(x,yy,h+4.466),.15,12)
    if len(letters)!=65:
        raise AssertionError('Expected 52 berth, 8 lock, 4 area and 1 bridge legends')
    to_mesh(letters)
    if font and not font.users:bpy.data.fonts.remove(font)
    scene['标牌说明']='靠船墩每岸每段由闸向外编号 01–13，画面示意。板面样式、尺寸及位置非实测，不可用于导航。'

