"""Cycles water for the Madao study. No image of the site is baked into the water.
The surfaces already have different levels and variable solid thickness. Represent
the coloured light returned by this turbid river with an opaque scattering term,
plus the angular specular response of the air/water interface. No transmission
through the artificial undersides of the section meshes.
"""
import bpy
import numpy as np
import math
from canal_fetch import NX,NY,NEAR,FAR,WATER,GRID,packed_field

SLOPES='水面波谱 · 两向坡度'
GROUP='马道 · 水面风浪与天光'
TILE=36.
# Mean colour, near-bank sediment, exposure, unresolved slope roughness.
ZONES={
    'channel':(WATER[0],'395445','6c6f50',1.,.037),
    'pools':(WATER[1],'3d5543','656e50',.42,.058),
    'lock':('闸室水面 · 墙间静水','374e46','5b674b',.366,.043),
    'spill':('中间渠道 · 遮风水面','3e5647','6f7353',.565,.041),
    'pond':('廊桥 · 浅水','48543a','5e5b3d',.12,.047),
}
def lin(c):
    return tuple(((int(c[j:j+2],16)/255+.055)/1.055)**2.4 for j in (0,2,4))+(1.,)

def spectrum():
    # Periodic 2D slope pairs of a directional random height field.
    # A sum of two broad, independent spectral bands avoids a single,
    # mechanically spaced set of sine crests. Spatial frequencies are cycles/m.
    n=1024
    k=np.fft.fftfreq(n,d=TILE/n)
    kx=k[None,:];ky=k[:,None]; q=np.hypot(kx,ky);q[0,0]=1.
    rng=np.random.default_rng(886123)
    w=np.zeros((n,n),np.complex128)
    for angle,peak,width,directivity,gain in ((.32,1/1.43,.64,6.,1.),(-.51,1/.41,.73,2.8,.52)):
        proj=(kx*math.cos(angle)+ky*math.sin(angle))/q
        # Use an even real envelope on the FFT of white noise, so the
        # conjugate symmetry and the reality of the gradient are preserved.
        env=np.exp(-.5*(np.log(q/peak)/width)**2)*(.018+abs(proj)**directivity)
        band=np.fft.fft2(rng.standard_normal(q.shape))*env/(q*q)
        band*=np.exp(-.35*(q/9.)**4)
        w+=band*(gain/np.linalg.norm(band*q))
    w[0,0]=0.
    sx=np.fft.ifft2(-1j*kx*w).real
    sy=np.fft.ifft2(-1j*ky*w).real
    total=math.hypot(sx.std(),sy.std())
    a=np.ones((n,n,4),np.float32)
    a[:,:,0]=.5+sx/(total*5.8)
    a[:,:,1]=.5+sy/(total*5.8)
    a[:,:,2]=.5
    return np.clip(a,0,1)

def wave_image():
    im=bpy.data.images.get(SLOPES)
    if im and im.packed_file:return im
    a=spectrum()
    im=bpy.data.images.new(SLOPES,width=a.shape[1],height=a.shape[0],alpha=False,float_buffer=False,is_data=True)
    im.colorspace_settings.name='Non-Color'
    im.file_format='PNG'
    im.pixels.foreach_set(a.ravel());im.update();im.pack()
    im.filepath_raw='//Madao_slopes.png'
    return im

def zone_for(ob,i):
    if ob.name.startswith('生态廊桥'):return 'pond'
    if i==1:return 'pools'
    if ob.name.startswith(('闸室 · ','消落带、施工缝')):return 'lock'
    if ob.name.startswith(('桥下中间渠道','泄水渠道')):return 'spill'
    return 'channel'

class Graph:
    def __init__(self,tree):
        self.tree=tree
        self.nodes=tree.nodes
        self.nodes.clear()
        self.links=tree.links
    def node(self,kind,name=''):
        n=self.nodes.new('ShaderNode'+kind if not kind.startswith('Node') else kind)
        if name:n.label=name
        return n
    def put(self,slot,source):
        if hasattr(source,'is_output'):self.links.new(source,slot)
        else:slot.default_value=source
    def math(self,op,a,b,tag=''):
        m=self.node('Math',tag);m.operation=op
        self.put(m.inputs[0],a);self.put(m.inputs[1],b)
        return m.outputs[0]
    def add(self,a,b,tag=''):return self.math('ADD',a,b,tag)
    def mul(self,a,b,tag=''):return self.math('MULTIPLY',a,b,tag)
    def sub(self,a,b):return self.math('SUBTRACT',a,b)
    def vec(self,op,a,b=None,tag=''):
        m=self.node('VectorMath',tag);m.operation=op
        self.put(m.inputs[0],a)
        if b is not None:self.put(m.inputs[3 if op=='SCALE' else 1],b)
        return m.outputs[0]
    def sep(self,p):
        m=self.node('SeparateXYZ');self.put(m.inputs[0],p)
        return m.outputs
    def remap(self,x,a,b,c,d,tag='',ease=False):
        n=self.node('MapRange',tag)
        n.interpolation_type='SMOOTHSTEP' if ease else 'LINEAR'
        n.clamp=True
        for i,v in enumerate([x,a,b,c,d]):self.put(n.inputs[i],v)
        return n.outputs[0]
    def tex(self,src,coord,repeat,tag):
        n=self.node('TexImage',tag);n.image=src
        n.extension='REPEAT' if repeat else 'EXTEND'
        n.interpolation='Linear'
        self.put(n.inputs[0],coord)
        return n.outputs[0]
    def noise(self,p,s,r,slant,tag):
        n=self.node('TexNoise',tag)
        self.put(n.inputs['Vector'],self.vec('MULTIPLY',p,slant))
        n.inputs['Scale'].default_value=s;n.inputs['Detail'].default_value=r
        n.inputs['Roughness'].default_value=.54;n.inputs['Distortion'].default_value=.32
        return n.outputs
    def mix(self,a,b,t,tag='',blend='MIX'):
        n=self.node('MixRGB',tag);n.blend_type=blend
        self.put(n.inputs[0],t);self.put(n.inputs[1],a);self.put(n.inputs[2],b)
        return n.outputs[0]
    def layout(self,end):
        # Arrange by distance to output. Keep wire order stable and readable.
        depth={};seen={}
        def visit(n,k):
            if depth.get(n,-1)>=k:return
            if n not in seen:seen[n]=len(seen)
            depth[n]=k
            for sock in n.inputs:
                if sock.is_linked:visit(sock.links[0].from_node,k+1)
        visit(end,0)
        for k in sorted(set(depth.values())):
            nodes=sorted([q for q in depth if depth[q]==k],key=lambda n:seen[n])
            heights=[{'TEX_IMAGE':345,'TEX_NOISE':490,'MAP_RANGE':325,'VECTOR_MATH':260,
                      'NEW_GEOMETRY':342,'GROUP_INPUT':274,'MIX_RGB':222}.get(n.type,210) for n in nodes]
            y=sum(heights)*.5
            for n,h in zip(nodes,heights):
                n.location=(380-325*k,y);n.width=231 if n.label else 194;y-=h
        for n in list(self.nodes):
            if n not in depth:self.nodes.remove(n)


def build_waves(exposure,normal):
    group=bpy.data.node_groups.get(GROUP)
    if group is None:group=bpy.data.node_groups.new(GROUP,'ShaderNodeTree')
    group.interface.clear()
    for name,value,lo,hi in [('受风程度',1.,0.,1.7),('波纹强度',1.,0.,2.),('静水粗糙度',.024,0.,.45)]:
        s=group.interface.new_socket(name=name,in_out='INPUT',socket_type='NodeSocketFloat')
        s.min_value=lo;s.max_value=hi;s.default_value=value
    for title in ('水体散射','近岸水色'):
        group.interface.new_socket(name=title,in_out='INPUT',socket_type='NodeSocketColor')
    for nm,key in [('散射色','Color'),('粗糙度','Float'),('水面法线','Vector')]:
        group.interface.new_socket(name=nm,in_out='OUTPUT',socket_type='NodeSocket'+key)
    g=Graph(group)
    inp=g.node('NodeGroupInput');end=g.node('NodeGroupOutput')
    geo=g.node('NewGeometry','世界坐标 · 单位米')
    P=geo.outputs['Position']
    a=g.math('ABSOLUTE',g.sep(P)[0],0)
    # Near grid: 0.75 m/pixel in the lock area. Far grid: 5 m/pixel on the bends.
    def field(spec,start):
        d,ny=spec
        coord=g.vec('MULTIPLY',P,(1/(NX*d),1/(NY*d),0))
        coord=g.vec('ADD',coord,(.5,(start+ny*.5)/NY,0.))
        return g.tex(exposure,coord,False,'风区 · %.2f m 网格'%d)
    lookup=g.mix(field(NEAR,0),field(FAR,NEAR[1]),g.remap(a,770,944,0.,1.,'主航道与弯道衔接',True))
    available,edge,level=g.sep(lookup)
    puff=g.noise(P,.0135,2.6,(.835,1.456,.11),'大尺度阵风')[0]
    streak=g.noise(P,.057,1.8,(.604,1.89,.23),'风痕与局部平静带')[0]
    gust=g.remap(g.add(g.mul(puff,.71),g.mul(streak,.29)),.369,.648,.172,1.311,'风力变化',True)
    openness=g.remap(available,.0,.94,.15,.99,'离岸风程')
    lee=g.mul(openness,g.sub(1.,g.mul(edge,.425)),'背风区衰减')
    drive=g.mul(g.mul(lee,gust),inp.outputs[0],'不同水域的风浪强度')
    # Change the height and the width of the specular lobe separately.
    # Calm sheltered water reflects sharper, continuous silhouettes.
    rough=g.add(inp.outputs[2],g.mul(drive,.117),'微波粗糙度')
    warp=g.noise(P,.091,2.,(.65,1.23,.27),'波群弯曲')[1]
    bend=g.vec('SUBTRACT',warp,(.5,.5,.5))
    ps=g.vec('ADD',P,g.vec('MULTIPLY',bend,(3.4,1.9,0.)))
    def wave(q,d,tag):
        uv=g.vec('MULTIPLY',q,(1./d,1./d,0.))
        field=g.tex(normal,uv,True,tag)
        return g.vec('MULTIPLY',g.vec('SUBTRACT',field,(.5,.5,.5)),(5.8,5.8,0.))
    bend2=g.vec('SUBTRACT',g.noise(P,.028,2.4,(1.03,.716,.23),'阵风边缘的波峰偏转')[1],(.5,.5,.5))
    pl=g.vec('ADD',ps,g.vec('MULTIPLY',bend2,(22.,14.,0.)))
    long=wave(pl,TILE*4.76,'长波 · 风区内起伏')
    middle=wave(ps,TILE,'短浪 · 主风向')
    def turn(v,angle):
        rot=g.node('VectorRotate')
        rot.rotation_type='Z_AXIS'
        g.put(rot.inputs['Vector'],v);g.put(rot.inputs['Angle'],angle)
        return rot.outputs[0]
    fine=turn(wave(turn(P,.896),TILE*.242,'细波 · 近岸反光'),-.896)
    slope=g.vec('ADD',g.vec('SCALE',long,.045),g.vec('SCALE',middle,.081))
    slope=g.vec('ADD',slope,g.vec('SCALE',fine,.081))
    scale=g.mul(g.add(.22,g.mul(drive,.868)),inp.outputs[1],'波面倾角')
    N=g.vec('NORMALIZE',g.vec('ADD',geo.outputs['Normal'],g.vec('SCALE',slope,scale)),tag='坡度转法线')
    # Restrained colour variation follows the watercourse, independent of wind.
    wisp=g.noise(P,.0125,3.8,(.74,.81,.137),'弯曲的缓流边缘')[1]
    ws=g.vec('ADD',P,g.vec('MULTIPLY',g.vec('SUBTRACT',wisp,(.5,.5,.5)),(63.,96.,2.)))
    sep=g.noise(ws,.006,3.6,(.663,1.094,.041),'长向浑浊带')[0]
    silt=g.mul(g.remap(sep,.274,.696,.036,.425,'水体缓慢混合',True),g.add(.52,g.mul(level,.46)))
    tone=g.mix(inp.outputs[3],inp.outputs[4],g.add(silt,g.mul(edge,.09)),'浑水的散射色')
    ao=g.node('AmbientOcclusion','墙脚与船边接触暗部')
    ao.samples=3;ao.inputs['Distance'].default_value=4.6
    tone=g.mix(tone,ao.outputs['Color'],.76,'环境遮蔽','MULTIPLY')
    g.put(end.inputs[0],tone);g.put(end.inputs[1],rough);g.put(end.inputs[2],N)
    g.layout(end)
    return group

def setup(m,group,zone):
    name,c1,c2,drive,rough=ZONES[zone]
    m.use_nodes=True
    m.diffuse_color=lin(c1);m.roughness=.067+.094*drive;m.metallic=0.
    g=Graph(m.node_tree)
    q=g.node('Group','水域 · '+name.split(' · ')[0]);q.node_tree=group
    q.width=298;q.location=(-590,185)
    q.inputs[0].default_value=drive;q.inputs[1].default_value=1.
    q.inputs[2].default_value=rough
    q.inputs[3].default_value=lin(c1);q.inputs[4].default_value=lin(c2)
    bs=g.node('BsdfPrincipled','风浪水面 · 无附加清漆')
    bs.location=(-178,196);bs.width=296
    bs.inputs['IOR'].default_value=1.333
    bs.inputs['Specular IOR Level'].default_value=.5
    bs.inputs['Base Color'].default_value=m.diffuse_color
    bs.inputs['Roughness'].default_value=m.roughness
    for i,key in enumerate(('Base Color','Roughness','Normal')):g.put(bs.inputs[key],q.outputs[i])
    end=g.node('OutputMaterial');end.location=(230,195);g.put(end.inputs[0],bs.outputs[0])
    m['水面说明']='由真实场景光线生成倒影。受风程度控制本水域波动，风区由静态建筑、水域和船体位置估算。'

def apply(scene):
    scene_objects=list(scene.objects)
    exposure=packed_field(scene)
    waves=build_waves(exposure,wave_image())
    mats={}
    for key,(name,*_) in ZONES.items():
        m=bpy.data.materials.get(name) or bpy.data.materials.new(name)
        setup(m,waves,key);mats[key]=m
    for ob in scene_objects:
        if ob.type!='MESH':continue
        for j,m in enumerate(list(ob.data.materials)):
            if not m or m.name not in WATER:continue
            k=zone_for(ob,WATER.index(m.name))
            ob.data.materials[j]=mats[k]
            # The inlet joins the upstream approach at 62.1 m. Only the
            # separate, enclosed middle reach uses the sheltered settings.
            if k=='spill' and ob.name.startswith('泄水渠道'):
                upstream=ob.data.materials.find(WATER[0])
                if upstream<0:
                    upstream=len(ob.data.materials)
                    ob.data.materials.append(mats['channel'])
                for f in ob.data.polygons:
                    if f.material_index==j and (ob.matrix_world @ f.center).x<-170.:
                        f.material_index=upstream
    scene['水面']='按开阔航道、闸室、省水池、中间渠道与浅水分区。水色、风向、波纹按日间场景估计，水位固定。倒影随观察方向变化。'
    print('WATER zones',[(key,m.users) for key,m in mats.items()],flush=True)


def validate(scene):
    """Check packed data, world-scale mapping and every water material after re-opening."""
    group=bpy.data.node_groups[GROUP]
    assert len(group.nodes)>30
    maps={}
    for name,w,h in ((GRID,NX,NY),(SLOPES,1024,1024)):
        im=bpy.data.images[name]
        assert im.packed_file and im.packed_file.size>8000
        assert im.colorspace_settings.name=='Non-Color'
        assert tuple(im.size)==(w,h)
        assert any(n.type=='TEX_IMAGE' and n.image==im for n in group.nodes)
        a=np.empty((h,w,4),np.float32)
        im.pixels.foreach_get(a.reshape(-1))
        assert np.isfinite(a).all()
        maps[name]=dict(size=[w,h],bytes=im.packed_file.size)
        if name==SLOPES:
            assert np.max(np.abs(a[:,:,:2].mean((0,1))-.5))<.009
            assert np.min(a[:,:,:2].std((0,1)))>.05
        else:
            def read(x,y):
                return round(float(a[int(NEAR[1]*.5+y/NEAR[0]),int(NX*.5+x/NEAR[0]),0]),3)
            # Same fetch field that controls the angle of the wavelets in Cycles.
            samples={'main_up':read(-500,0),'main_down':read(600,0),
                     'behind_island':read(330,173),'chamber':read(0,37)}
            assert min(samples['main_up'],samples['main_down'])>.75 and samples['behind_island']<.78,samples
            maps[name]['sampled_openness']=samples
    zones={}
    for k,(name,*_) in ZONES.items():
        m=bpy.data.materials[name]
        nodes=m.node_tree.nodes
        n=next(n for n in nodes if n.type=='GROUP' and n.node_tree==group)
        bs=next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
        assert abs(bs.inputs['IOR'].default_value-1.333)<.001
        assert all(bs.inputs[key].is_linked for key in ('Normal','Base Color','Roughness'))
        hits=[o.name for o in scene.objects if o.type=='MESH' and name in o.data.materials]
        assert hits,name
        zones[name]={'objects':hits,'wind':round(n.inputs[0].default_value,3),
                     'waves':round(n.inputs[1].default_value,3),
                     'calm_roughness':round(n.inputs[2].default_value,3)}
    return {'packed_fields':maps,'zones':zones}


def portable_water(scene):
    """Equivalent small-wave normals for glTF. Only use in a disposable export copy."""
    if not any(o.type=='MESH' for o in scene.objects):raise ValueError('empty scene')
    im=bpy.data.images[SLOPES]
    w,h=im.size
    p=np.empty((h,w,4),np.float32)
    im.pixels.foreach_get(p.reshape(-1))
    p[:,:,:2]=(p[:,:,:2]-.5)*(.086*5.8)
    p[:,:,2]=1.
    p[:,:,:3]=p[:,:,:3]/np.linalg.norm(p[:,:,:3],axis=2,keepdims=True)*.5+.5
    p[:,:,3]=1.
    normal=bpy.data.images.new('MadaoRipples',width=w,height=h,alpha=False,is_data=True)
    normal.colorspace_settings.name='Non-Color'
    normal.file_format='PNG'
    normal.pixels.foreach_set(p.reshape(-1));normal.update();normal.pack()
    normal.filepath_raw='//MadaoRipples.png'
    water=set()
    for name,c1,c2,drive,rough in ZONES.values():
        m=bpy.data.materials[name]
        water.add(name)
        t=m.node_tree
        bs=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
        # Preserve editable values from the Blender copy, including changed
        # colours and wave strength. The host viewer supplies environment light.
        controls=next(n for n in t.nodes if n.type=='GROUP' and n.node_tree.name==GROUP)
        drive,amp,rough,base,bank=(a.default_value for a in controls.inputs[:5])
        bs.inputs['Base Color'].default_value=[.854*a+.146*b for a,b in zip(base,bank)]
        bs.inputs['Roughness'].default_value=min(.9,rough+.066+.101*drive)
        image=t.nodes.new('ShaderNodeTexImage');image.image=normal
        n=t.nodes.new('ShaderNodeNormalMap')
        n.inputs['Strength'].default_value=(.17+.82*drive)*amp
        t.links.new(image.outputs['Color'],n.inputs['Color'])
        t.links.new(n.outputs['Normal'],bs.inputs['Normal'])
    assigned=set()
    for o in scene.objects:
        if o.type!='MESH' or 'count' in o:continue
        mesh=o.data
        if mesh in assigned or not any(m and m.name in water for m in mesh.materials):continue
        assigned.add(mesh)
        uv=mesh.uv_layers.new(name='River XY')
        mesh.uv_layers.active=uv
        uv.active_render=True
        # A common metre grid prevents UV resets at mesh joins.
        for loop in mesh.loops:
            v=o.matrix_world@mesh.vertices[loop.vertex_index].co
            uv.data[loop.index].uv=(v.x/TILE,v.y/TILE)
    return water

