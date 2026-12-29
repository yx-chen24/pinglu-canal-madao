"""06 片场 | 混凝土、日照、能见度和实景灯。全为原生 Blender 数据。"""
import math, bpy
from mathutils import Vector
from cycle_state import levels
from passage_timing import frame
from cycle_surface import _series

def nodes(t):
    def add(typ,x,y,label=''):
        n=t.nodes.new(typ);n.location=(x,y);n.label=label
        return n
    def plug(v,s):
        if hasattr(v,'is_output'): t.links.new(v,s)
        else:s.default_value=v
    return add,plug

def make_weather():
    """Metre-scale detail. Height input is driven by the same schedule as the ship."""
    g=bpy.data.node_groups.new('马道 06 · 模板拼缝、渗流与退水湿痕','ShaderNodeTree')
    add,p=nodes(g)
    for io in ('INPUT','OUTPUT'):
        for name,t in (('原色','Color'),('粗糙度','Float'),('法线','Vector')):
            g.interface.new_socket(name=name,in_out=io,socket_type='NodeSocket'+t)
    i=add('NodeGroupInput',560,890);out=add('NodeGroupOutput',2000,530)
    geo=add('ShaderNodeNewGeometry',-2500,800)
    def mathop(op,a,b,x,y,clamp=False):
        n=add('ShaderNodeMath',x,y);n.operation=op;n.use_clamp=clamp
        p(a,n.inputs[0]);p(b,n.inputs[1]);return n.outputs[0]
    def xyz(src,x,y):
        n=add('ShaderNodeSeparateXYZ',x,y);p(src,n.inputs[0]);return n.outputs
    def noise(stretch,x,y,tag):
        v=add('ShaderNodeVectorMath',x-205,y);v.operation='MULTIPLY'
        p(geo.outputs[0],v.inputs[0]);p(stretch,v.inputs[1])
        n=add('ShaderNodeTexNoise',x,y,tag);p(v.outputs[0],n.inputs[0])
        n.inputs['Scale'].default_value=1;n.inputs['Detail'].default_value=3.2;n.inputs['Roughness'].default_value=.58
        return n.outputs[0]
    def mul(a,b,x,y):return mathop('MULTIPLY',a,b,x,y)
    def diff(a,b,x,y):return mathop('SUBTRACT',a,b,x,y)
    def absn(a,x,y):return mathop('ABSOLUTE',a,0,x,y)
    def gain(a,k,x,y):return mathop('MULTIPLY',a,k,x,y,True)
    x,y,z=xyz(geo.outputs[0],-2260,910)
    nx,ny,nz=xyz(geo.outputs['Normal'],-2260,610)
    vertical=diff(1,absn(nz,-2020,650),-1800,650)
    # Model space datum bound to the operating chamber only. Retain original
    # stationary low chamber, upstream, downstream and the three side pools.
    def between(v,a,b,u,w):
        return mul(mathop('GREATER_THAN',v,a,u,w),mathop('LESS_THAN',v,b,u,w-192),u+205,w)
    box=mul(between(x,-165,177,-2040,-950),between(y,16.9,57.1,-2040,-1350),-1610,-1030)
    level=add('ShaderNodeValue',-1610,-1370,'一线实时水位 · m').outputs[0]
    for f in sorted({1,5400,*range(1051,1652,3),*range(3751,4352,3)}):
        level.default_value=levels((f-1)/30)[0];level.keyframe_insert('default_value',frame=f)
    for fc in g.animation_data.action.fcurves:
        for k in fc.keyframe_points:k.interpolation='LINEAR'
    streak=noise((2.8,2.8,.122),-1440,1180,'沿墙挂流')
    bloom=noise((.24,.24,.135),-1430,795,'干湿斑块')
    grit=noise((5.,5.,2.75),-1440,370,'矿物析出')
    wash=gain(diff(streak,.51,-1210,1220),6.0,-995,1190)
    patches=gain(diff(bloom,.36,-1200,850),4.7,-980,850)
    traces=mul(vertical,mul(wash,patches,-750,1070),-540,1060)
    # Stagger 3.3 m panels on transverse and longitudinal faces. The original
    # modeled contraction joints, wells and ladder slots remain visible.
    horizon=mathop('ADD',mul(x,absn(ny,-1810,310),-1200,125),mul(y,absn(nx,-1810,50),-1200,-75),-982,50)
    period=mathop('PINGPONG',horizon,1.65,-770,60)
    seam=mul(vertical,gain(diff(.042,period,-570,110),39,-360,100),-160,100)
    stain=mul(gain(diff(.325,period,-560,-110),3.08,-356,-104),patches,-151,-105)
    oxide=mul(mathop('MAXIMUM',traces,mul(stain,vertical,45,-90),250,100),.68,500,140)
    # Soft irregular wetting front, retained dampness above it, pale salt line.
    dz=mathop('ADD',diff(z,level,-1220,-1000),mul(diff(grit,.50,-1200,-589),.49,-971,-580),-736,-907)
    rel=mul(box,vertical,-930,-1240)
    near=mul(rel,gain(diff(.48,dz,-540,-700),2.05,-335,-690),-115,-693)
    salt=mul(rel,gain(diff(.07,absn(diff(dz,.57,-774,-489),-555,-483),-335,-468),15,-123,-483),84,-453)
    damp=mul(rel,gain(diff(7.5,dz,-538,-1145),.128,-321,-1140),-112,-1140)
    wet=mathop('MAXIMUM',near,mul(damp,mathop('ADD',mul(bloom,.56,-118,-909),.395,90,-914),284,-1201),483,-840)
    def tint(c,b,fac,x,y,mode='MULTIPLY'):
        n=add('ShaderNodeMixRGB',x,y);n.blend_type=mode
        for j,v in enumerate((fac,c,b)):p(v,n.inputs[j])
        return n.outputs[0]
    c=tint(i.outputs[0],(.46,.34,.245,1),oxide,796,800)
    c=tint(c,(.40,.39,.36,1),seam,1000,800)
    c=tint(c,(.24,.32,.325,1),wet,1200,800)
    c=tint(c,(.41,.405,.32,1),mul(salt,.37,798,-320),1400,800,'MIX')
    p(c,out.inputs[0])
    r=tint(i.outputs[1],(.32,.32,.32,1),wet,1420,491,'MIX');p(r,out.inputs[1])
    bump=add('ShaderNodeBump',1400,145,'模板接缝');bump.invert=True
    p(.32,bump.inputs['Strength']);p(.022,bump.inputs['Distance']);p(seam,bump.inputs['Height'])
    p(i.outputs[2],bump.inputs['Normal']);p(bump.outputs[0],out.inputs[2])
    return g

def exterior(o):
    return not any(c.name.startswith('12 动态横剖') for c in o.users_collection) and '横剖' not in o.name

def walls(sc):
    g=make_weather();memo={};count=0
    for o in sc.objects:
        if o.type!='MESH' or not exterior(o):continue
        for sl in o.material_slots:
            m=sl.material
            if not m or m.name not in ('清水混凝土 · 浅灰','混凝土 · 阴面','消落带 / 水迹','浅灰色压顶','桥面 | 淡青灰混凝土'):continue
            if m not in memo:
                w=m.copy();memo[m]=w;w.name='风化 06 | '+m.name;t=w.node_tree
                add,p=nodes(t);bs=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
                n=add('ShaderNodeGroup',*bs.location);n.node_tree=g;n.width=246
                bs.location.x+=360
                for a in t.nodes:
                    if a.type=='OUTPUT_MATERIAL':a.location.x+=360
                for j,k in enumerate(('Base Color','Roughness','Normal')):
                    sock=bs.inputs[k]
                    if sock.is_linked:p(sock.links[0].from_socket,n.inputs[j])
                    elif j==2:p(add('ShaderNodeNewGeometry',n.location.x-200,n.location.y-595).outputs['Normal'],n.inputs[j])
                    else:p(sock.default_value,n.inputs[j])
                    p(n.outputs[j],sock)
            sl.link='OBJECT';sl.material=memo[m];count+=1
    return dict(materials=len(memo),slots=count)


# Lighting continuity within shots. Exterior time passes across the cutaways.
# Each profile is (solar elevation, azimuth, direct illuminance, solar colour,
# sky multiplier, HDR tint, aerial tint, haze amount, start, falloff, practicals).
P={
 '晨雾':(13.,-46.,4.25,(1,.665,.389),.78,(.94,1.05,1.27),(.62,.676,.72),.64,262,1880,.008),
 '晨光':(22.,-58.,4.45,(1,.786,.552),.94,(.935,1.041,1.17),(.556,.603,.685),.675,39,1550,.002),
 '日间':(47.81,95.7,4.69,(1,.933,.817),1.31,(.913,1.003,1.049),(.383,.481,.619),0.,2400,3150,0.),
 '暖阳':(30.,-104.,5.4,(1.,.736,.465),1.14,(1.,1.05,1.13),(.64,.56,.52),.56,62,1670,.002),
 '斜阳':(14.,-127.,5.9,(1.,.485,.191),.67,(1.34,1.03,1.035),(.88,.516,.267),.71,35,1610,.094),
 '暮色':(9.,-147.,4.3,(1.,.388,.144),.46,(1.34,1.025,1.19),(.686,.336,.207),.71,62,1640,.23),
 '蓝调':(12.,-152.,.78,(1.,.388,.214),.235,(.745,.83,1.294),(.233,.205,.282),.59,90,1340,.65),
 '夜航':(31.,-128.,.237,(.51,.715,1.),.147,(.316,.557,1.03),(.053,.081,.153),.57,64,1370,1.),
 '远夜':(31.,-128.,.263,(.51,.715,1.),.16,(.35,.572,1.05),(.048,.076,.142),.625,255,1940,1.)}
PLAN=[(1,'晨雾'),(195,'晨雾'),(196,'晨光'),(1152,'晨光'),(1153,'日间'),(frame(50.65)-1,'日间'),(frame(50.65),'暖阳'),(frame(61.85),'暖阳'),(frame(74.35),'斜阳'),(frame(86.1),'斜阳'),(2700,'斜阳'),(2701,'暮色'),(frame(105.65),'暮色'),(frame(118),'蓝调'),(3750,'蓝调'),(3751,'日间'),(4200,'日间'),(4201,'夜航'),(frame(173.5)-1,'夜航'),(frame(173.5),'远夜'),(5400,'远夜')]
def key(obj,path,val,f):
    setattr(obj,path,val);obj.keyframe_insert(data_path=path,frame=f)
def linear(*owners):
    for o in owners:
        if o.animation_data and o.animation_data.action:
            for fc in o.animation_data.action.fcurves:
                for k in fc.keyframe_points:k.interpolation='LINEAR'
def power(o,prop,full):
    for f,k in PLAN:key(o,prop,full*P[k][-1],f)

def weather(sc):
    # Distinct light datablock. No changes to the sun in scenes 01-05.
    sun=next(o for o in sc.objects if o.type=='LIGHT' and o.data.type=='SUN')
    sun.data=sun.data.copy();sun.name='06 · 日月光';sun.data.name='06 · 直射光'
    w=sc.world;w.name='06 · 江面晨雾  落日  夜空'
    w.animation_data_clear();mi=w.mist_settings
    t=w.node_tree;add,p=nodes(t)
    bg=next(n for n in t.nodes if n.type=='BACKGROUND')
    sky=t.nodes['Vector Math.001']
    direction=t.nodes['Texture Coordinate'].outputs['Generated']
    dot=add('ShaderNodeVectorMath',-680,-586,'太阳方向');dot.operation='DOT_PRODUCT'
    p(direction,dot.inputs[0])
    disk=add('ShaderNodeMath',-434,-585,'太阳周边散射');disk.operation='POWER'
    disk.inputs[1].default_value=14.
    positive=add('ShaderNodeClamp',-680,-840);p(dot.outputs['Value'],positive.inputs[0])
    p(positive.outputs[0],disk.inputs[0])
    glow=add('ShaderNodeVectorMath',-203,-580,'天际暖光');glow.operation='SCALE'
    p(disk.outputs[0],glow.inputs['Scale'])
    total=add('ShaderNodeVectorMath',36,-280,'环境光与天际辉光');total.operation='ADD'
    p(bg.inputs[0].links[0].from_socket,total.inputs[0]);p(glow.outputs[0],total.inputs[1]);p(total.outputs[0],bg.inputs[0])
    bg.location=(270,120);t.nodes['World Output'].location=(510,110)
    ct=sc.node_tree;mix=ct.nodes['Mix'];distance=ct.nodes['Math']
    # Small lens bloom on the brightest fixture sources. In Blender 4.5 the
    # socket-based glare node supersedes most legacy properties.
    glare=ct.nodes.new('CompositorNodeGlare');glare.location=(285,55);glare.label='灯光柔晕'
    glare.glare_type='FOG_GLOW';glare.quality='MEDIUM'
    for k,v in [('Threshold',1.2),('Strength',.24),('Size',.31),('Smoothness',.34)]:
        if k in glare.inputs:glare.inputs[k].default_value=v
    output=ct.nodes['Composite'];output.location.x=576
    ct.links.new(mix.outputs[0],glare.inputs[0]);ct.links.new(glare.outputs[0],output.inputs[0])
    for f,k in PLAN:
        a,b,j,c,br,h,m,fog,start,depth,n=P[k]
        a,b=map(math.radians,(a,b));v=Vector((math.cos(a)*math.cos(b),math.cos(a)*math.sin(b),math.sin(a)))
        key(sun,'rotation_euler',(-v).to_track_quat('-Z','Y').to_euler(),f)
        key(sun.data,'energy',j,f);key(sun.data,'color',c,f);key(sun.data,'angle',.022 if not n else .033,f)
        key(sky.inputs[1],'default_value',h,f);key(bg.inputs[1],'default_value',br,f)
        key(dot.inputs[1],'default_value',v,f)
        glowcol=(0,0,0) if not n else (.035,.076,.145) if n>=.95 else (1.35,.485,.137) if n>=.09 else (.455,.239,.115)
        key(glow.inputs[0],'default_value',glowcol,f)
        key(distance.inputs[1],'default_value',fog,f);key(mix.inputs[2],'default_value',m+(1.,),f)
        key(mi,'start',start,f);key(mi,'depth',depth,f)
        if 'Strength' in glare.inputs:key(glare.inputs['Strength'],'default_value',0. if not n else .1+.26*n,f)
    linear(w,t,ct,sun,sun.data)
    sc['时段']='1 晨雾  |  196 晨光  |  2232 斜阳  |  2701 暮色  |  3541 蓝调  |  4201 夜航。横剖保持日光。'

def lighting(sc):
    layer=bpy.data.collections.new('16  灯光 · 闸墙与船舶');sc.collection.children.link(layer)
    def source(name,color,watts):
        m=bpy.data.materials.new('照明 06 | '+name);m.use_nodes=True
        bs=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        bs.inputs['Emission Color'].default_value=(*color,1)
        power(bs.inputs['Emission Strength'],'default_value',watts);linear(m.node_tree)
        return m
    warm=(1.,.602,.29);neutral=(1.,.855,.65);cool=(.655,.841,1.)
    glass=[source('暖白灯罩',warm,18.),source('冷白灯罩',cool,21.),source('门机检修灯',neutral,17.)]
    verts=[];faces=[];ids=[]
    def plate(pos,sx,sy,j):
        x,y,z=pos
        for dz in (-.019,.019):
            for a,b in ((-1,-1),(1,-1),(1,1),(-1,1)):verts.append((x+a*sx/2,y+b*sy/2,z+dz))
        for f in [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]:
            faces.append(tuple(len(verts)-8+i for i in f));ids.append(j)
    lights={}
    def light(name,pt,rgb,lum,size=1.1,aim=None,parent=None):
        key=(rgb,lum,size,aim is None)
        if key not in lights:
            ld=bpy.data.lights.new(name,'AREA' if aim else 'POINT');ld.color=rgb
            if aim:ld.shape='DISK';ld.size=size
            else:ld.shadow_soft_size=size
            power(ld,'energy',lum);linear(ld);lights[key]=ld
        ob=bpy.data.objects.new(name,lights[key]);layer.objects.link(ob);ob.location=pt
        if aim:ob.rotation_euler=Vector(aim).to_track_quat('-Z','Y').to_euler()
        if parent:
            ob.parent=parent
            for prop in ('hide_viewport','hide_render'):
                _series(ob,prop,[(1,True),(2701,False)],mode='CONSTANT')
        return ob
    # Pick the undersides of physical housings generated by palette.lamp and
    # bridge.py. Use area/height + dimensions to exclude paint and handrails.
    found=set();count=0
    for o in list(sc.objects):
        if o.type!='MESH' or not exterior(o):continue
        slots={i for i,s in enumerate(o.material_slots) if s.material and s.material.name=='门架 · 象牙白'}
        if not slots:continue
        for f in o.data.polygons:
            if f.material_index not in slots or len(f.vertices)!=4 or abs(f.normal.z)<.99:continue
            bridge='单挑臂道路灯' in o.name
            if abs(f.area-(.83*.31 if bridge else .48*1.10))>.0006:continue
            x,y,z=o.matrix_world@f.center
            if not (40<z<112 and abs(x)<1500):continue
            coord=(round(x,2),round(y,2))
            if coord in found:continue
            found.add(coord)
            ch=abs(x)<135 and abs(y)<56 and abs(z-76.52)<.08
            tint=0 if bridge or not ch or y<0 else 1
            z=77.187 if bridge else z-.047 if z%1<.52 or ch and z<76.52 else z-.095
            plate((x,y,z),.82 if bridge else .46,.305 if bridge else 1.08,tint)
            if ch or bridge or abs(x)<265 or count%3==0:
                tilt=(37*(1 if y>0 else -1)-y)*.37 if ch else 0.
                light('灯杆 · '+str(count+1),(x,y,z-.091),warm if not tint else cool,
                      205. if bridge else (1060. if y>0 else 690.) if ch else 169.,1.55,(0,tilt,-10))
            count+=1
    # Each of the four rectangular floodlight lenses has two vertical
    # faces. Cluster these by tower and focus the light towards the fairway.
    towers={}
    for o in list(sc.objects):
        if '引航道 · 高杆照明' not in o.name:continue
        for f in o.data.polygons:
            if f.normal.y<.99 or abs(f.area-.625*.498)>.0008:continue
            x,y,z=o.matrix_world@f.center
            sg=1 if y>0 else -1
            towers.setdefault((round(x),round(y,2),round(z,2)),[]).append(x)
    positions=[]
    for (_,y,z),xs in sorted(towers.items()):
        if positions and positions[-1][1:]==(y,z) and min(xs)-positions[-1][0][-1]<2.:
            positions[-1][0].extend(sorted(xs))
        else:positions.append((sorted(xs),y,z))
    for xs,y,z in positions:
        x=sum(xs)/len(xs);sg=1 if y>0 else -1
        light('引航道 · 高杆照明',(x,y-.55*sg,z),neutral if y<0 else cool,2760.,2.7,(0.,-.91*sg,-1.))
    for base in (-181.,176.):
        for dx in (-15.5,15.5):
            for y in (-77,-47,-25,0,25,47,77):
                x=base+dx
                plate((x,y,80.85),1.33,.56,2)
                light('门架 · 向下投光',(x,y,80.71),neutral if dx<0 else warm,1390,2.25,(0,0,-1))
            for y in (-58,-15,15,58):
                light('门架 · 立面',(base+dx+math.copysign(2.18,dx),y,70.63),warm,246,1.65,(-.22*math.copysign(1,dx),0,1))
    ship=next(o for o in sc.objects if o.get('cycle_up_ship'))
    for sg in (-1.,1.):
        light('船楼 · 舷侧',(sg*6.3,-35.1,10.3),warm,29,.86,(sg*.14,0.,-1.),ship)
        light('载货甲板 · 泛光',(sg*4.77,-33.71,11.93),neutral,455,1.2,(0,1.,-.46),ship)
        light('艏甲板 · 作业',(sg*.98,44.64,5.68),warm,37,.85,(0,-.68,-1.),ship)
    me=bpy.data.meshes.new('沿岸灯罩');me.from_pydata(verts,[],faces);me.update()
    for m in glass:me.materials.append(m)
    me.polygons.foreach_set('material_index',ids)
    o=bpy.data.objects.new('灯罩 · 闸顶、桥面和门架',me);layer.objects.link(o)
    colors={'船 | 舷灯红':((1.,.013,.003),28.),'船 | 舷灯绿':((.005,1.,.094),22.),
            '船 | 舷窗':(warm,.65),'玻璃 · 天光':(warm,.132),'建筑幕墙 · 蓝灰':(neutral,.227),
            '运维｜前照灯':(neutral,8.),'运维｜尾灯':((1.,.013,.003),5.),
            '运维｜警示灯':((1.,.35,.008),6.)}
    overrides={}
    for o in sc.objects:
        if o.type!='MESH' or not exterior(o):continue
        for sl in o.material_slots:
            m=sl.material
            if not m or m.name not in colors:continue
            original=m
            mast='引航道 · 高杆照明' in o.name
            m=(m,mast)
            if m not in overrides:
                mod=original.copy();mod.name='照明 06 | '+('高杆灯' if mast else original.name);overrides[m]=mod
                rgb,strength=(cool,32.) if mast else colors[original.name]
                bs=next(n for n in mod.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
                bs.inputs['Emission Color'].default_value=(*rgb,1.)
                power(bs.inputs['Emission Strength'],'default_value',strength);linear(mod.node_tree)
            sl.link='OBJECT';sl.material=overrides[m]
    return dict(housings=count,masts=len(positions),lights=len(layer.objects)-1,windows=len(overrides))


def details(sc):
    from mathutils import Vector
    layer=bpy.data.collections.new('17  特写 · 选相机后 Ctrl 小键盘 0')
    sc.collection.children.link(layer)
    sc.camera['分镜主相机']=True
    shots=[('测量组',(-49.6,22.65,69.108),(-57.817,17.589,67.985),40,True),
           ('巡检车',(85.61,51.76,69.60),(77.4,56.9,67.94),36,True),
           ('消落带',(82.,26.9,40.5),(16.,20.16,39.2),55,False),
           ('船闸中轴',(-390.,34.,70.),(-166.,37.,71.),48,False)]
    for i,(s,loc,target,mm,dof) in enumerate(shots):
        name='06 特写 | '+s;cam=bpy.data.cameras.new(name)
        o=bpy.data.objects.new(name,cam);layer.objects.link(o)
        o.location=loc;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
        o['特写']=s;cam.clip_start=.06;cam.clip_end=10500;cam.lens=mm
        cam.dof.use_dof=dof;cam.dof.focus_distance=(Vector(target)-o.location).length
        cam.dof.aperture_fstop=4
