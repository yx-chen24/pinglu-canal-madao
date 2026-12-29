"""06 场景局部水面。只在生成时调用，保存后可独立播放。
保留原始米制波谱、升降水面与随船坐标。扰动为视觉近似，不计算水动力。
"""
import bpy
from canal_water import Graph
from cycle_surface import GATES, END, _series
from cycle_state import EVENTS
from passage_timing import frame
from passage_gates import CY, HEEL, SLOPE, WALL


def _control(sc):
    # X/Y 跟随启闭速度并保留短暂余波。Z 只有在充泄水时非零。
    # 只更新空物体变换，不在渲染过程中修改材质或重编译节点。
    ctrl=bpy.data.objects.new('水面扰动 · X上闸首 Y下闸首 Z充泄水',None)
    sc.collection.objects.link(ctrl)
    ctrl.empty_display_size=.2
    ctrl['说明']='无量纲。各门叶按自身旋转轴定位，启闭后约 1.6 秒余波消退。'
    for axis,side in enumerate(('up','down','exchange')):
        if axis<2:
            spans=[pair for a,b,c,d in GATES[side] for pair in ((a,b),(c,d))]
        else:
            spans=[(frame(t),frame(t+5)) for t,_ in EVENTS]
        pts={1:0.,END:0.}
        for start,stop in spans:
            for k in range(17):
                u=k/16
                # Derivative of smoothstep. Mid-beat is the fastest part of the stroke.
                tail=.27*u*u if axis<2 else 0.
                pts[round(start+(stop-start)*u)]=min(1.,4*u*(1-u)+tail)
            if axis<2:
                pts[stop+20]=.104
                pts[stop+48]=0.
        _series(ctrl,'location',sorted(pts.items()),axis)
    return ctrl


def _upgrade(sc,waves):
    # Graph normally clears an existing tree. Extend the isolated copy instead.
    g=object.__new__(Graph)
    g.tree=waves
    g.nodes=waves.nodes
    g.links=waves.links
    def labelled(tag):return next(n for n in g.nodes if n.label==tag)
    def linked(n,i=0):return n.inputs[i].links[0].from_socket
    def product(x,*args):
        for y in args:x=g.mul(x,y)
        return x
    def smooth(x,a,b,tag=''):return g.remap(x,a,b,0.,1.,tag,True)
    def absolute(x):return g.math('ABSOLUTE',x,0.)
    def maximum(a,b):return g.math('MAXIMUM',a,b)
    def minimum(a,b):return g.math('MINIMUM',a,b)
    def coord(ob):
        n=g.node('TexCoord',ob.name.split(' · ')[0])
        n.object=ob
        return n.outputs['Object']
    def origin(ob):return g.vec('SUBTRACT',pos,coord(ob))
    def control(tag):
        return next(n.object for n in g.nodes if n.type=='TEX_COORD' and n.object and n.object.name.startswith(tag))

    end=next(n for n in g.nodes if n.type=='GROUP_OUTPUT')
    pos=next(n for n in g.nodes if n.type=='NEW_GEOMETRY').outputs['Position']
    flat=labelled('水面平动坐标').outputs[0]
    world_x,world_y,_=g.sep(flat)
    tick=origin(control('风波传播'))
    secs=g.sep(tick)[0]
    local=coord(control('艉流'))
    x,y,_=g.sep(local)
    amp=g.sep(g.vec('SUBTRACT',pos,local))[2]
    across=absolute(g.sub(world_y,CY))
    # Existing packed shoreline field: R wind fetch, G proximity, B elevation.
    edge=linked(labelled('离岸风程')).node.outputs[1]
    zone=next(n for n in g.nodes if n.type=='GROUP_INPUT').outputs[0]
    coarse=labelled('推进器扰动').outputs[0]
    spray=labelled('破碎泡沫').outputs[0]
    gust=labelled('风痕与局部平静带').outputs[0]
    packet=smooth(gust,.29,.67,'背风与阵风交界')
    # Separate counter-propagating short-wave spectrum. Reuse the packed slope
    # tile, with reflected azimuth and a slow transverse drift towards shore.
    image=labelled('细波 · 近岸反光').image
    q=g.vec('ADD',flat,g.vec('MULTIPLY',tick,(.09,-1.08,0.)))
    rot=g.node('VectorRotate')
    rot.rotation_type='Z_AXIS'
    g.put(rot.inputs['Vector'],q)
    g.put(rot.inputs['Angle'],-1.05)
    short=g.tex(image,g.vec('MULTIPLY',rot.outputs[0],(.035,.058,0.)),True,'岸边斜交短波')
    chop=g.vec('SUBTRACT',short,(.5,.5,.5))
    rot=g.node('VectorRotate')
    rot.rotation_type='Z_AXIS'
    g.put(rot.inputs['Vector'],chop)
    g.put(rot.inputs['Angle'],1.05)
    chop=g.vec('MULTIPLY',rot.outputs[0],(5.8,5.8,0.))
    shore=product(smooth(edge,.36,.98,'岸线衰减带'),zone,g.add(.32,g.mul(packet,.87)))
    # Additional dissolved colour is limited to wide, slow eddies. This is
    # most visible looking steeply down when Fresnel reflections are weak.
    tone=labelled('浑水的散射色')
    water_mass=labelled('长向浑浊带').outputs[0]
    ty=g.add(g.mul(water_mass,.55),g.mul(gust,.45))
    silt=smooth(ty,.328,.658,'水色分带')
    g.put(tone.inputs[0],g.add(linked(tone),g.add(g.mul(silt,.19),g.mul(shore,.098))))
    tint=g.mix((.77,.917,.96,1.),(1.084,1.053,1.028,1.),silt,'深浅水色')
    g.put(tone.inputs[1],g.mix(linked(tone,1),tint,1.,'悬沙浓淡','MULTIPLY'))
    # Foam breakup is shared by wakes and disturbed tips.
    fine=g.sep(short)[0]
    fleck=g.add(g.mul(coarse,.35),g.add(g.mul(spray,.39),g.mul(fine,.26)))
    lace=smooth(fleck,.418,.62,'浪尖碎沫')

    # Original port and starboard screws and bow profile are retained. The
    # old parallel pale bands are largely specular crests, only intermittently white.
    bow=labelled('艏侧白浪与双桨尾迹')
    fan_gain=next(n for n in g.nodes if n.type=='MATH' and n.operation=='MULTIPLY'
                  and not n.inputs[0].is_linked and abs(n.inputs[0].default_value-.46)<1e-5)
    fan_gain.inputs[0].default_value=.135
    # Vary the phase across wave packets to avoid ruler-straight V arms.
    for phase in [n for n in g.nodes if n.type=='MATH' and n.operation=='COSINE']:
        warp=g.add(g.mul(g.sub(coarse,.5),2.6),g.mul(g.sub(gust,.5),6.7))
        g.put(phase.inputs[0],g.add(linked(phase),warp))
    ahead=g.sub(-44.,x)
    width=g.add(5.0,g.mul(ahead,.065))
    dist=absolute(g.add(y,g.mul(g.sub(coarse,.5),4.5)))
    twin=absolute(g.sub(dist,3.05))
    ribbon=smooth(twin,width,.35)
    # The trailing aerated plume fades in place with the speed control.
    trail=product(amp,ribbon,smooth(ahead,.6,6.),smooth(ahead,131.,5.),smooth(dist,16.,13.6))
    vein=smooth(g.add(g.mul(coarse,.78),g.mul(spray,.22)),.34,.62)
    tint=product(trail,g.add(.2,g.mul(vein,.8)),.39)
    g.put(bow.inputs[1],g.mix(linked(bow,1),(.122,.255,.209,1.),tint,'桨后掺气带'))
    white=product(linked(bow),g.add(.19,g.mul(lace,1.14)))
    g.put(bow.inputs[0],g.remap(white,0.,1.,0.,.91,'艉迹破碎度'))
    bow.inputs[2].default_value=(.61,.764,.70,1.)

    # Radius is measured in each rotating leaf's own XY frame, independent of
    # the ship's direction and the chamber head. No flow painted across a shut gate.
    up,dn,exchange=g.sep(origin(_control(sc)))
    leaves={o.get('passage_leaf'):o for o in sc.objects if o.get('passage_leaf')}
    def radius(key,sgn):
        uv=coord(leaves[key])
        v=g.vec('ADD',uv,(SLOPE*HEEL,sgn*HEEL,0.))
        v=g.vec('MULTIPLY',v,(1.,1.,0.))
        n=g.node('VectorMath','门端距离 · 米')
        n.operation='LENGTH'
        g.put(n.inputs[0],v)
        return n.outputs['Value']
    def nearest(side):
        return minimum(radius(side+'_left',1.),radius(side+'_right',-1.))
    r0,r1=nearest('up'),nearest('down')
    gate=maximum(product(up,smooth(r0,13.,.5)),product(dn,smooth(r1,13.,.5)))
    r=minimum(r0,r1)
    phase=g.sub(g.add(g.mul(r,2.8),g.mul(coarse,3.8)),g.mul(secs,4.75))
    rings=g.math('SINE',phase,0.,'随门端向外传播')
    near=product(gate,smooth(r,5.8,1.1),smooth(fleck,.46,.651))
    # Distributed filling/emptying is subdued along wall strips. No fictitious
    # water jet issuing from the gates, no change to actual stage or shape keys.
    channel=product(exchange,smooth(absolute(world_x),157.,123.),
                    smooth(across,WALL+1.,WALL-.5),smooth(across,4.,WALL-.5))
    agitation=g.add(gate,product(channel,.55))
    # A single bump evaluation for the combined height fields.
    b=labelled('船行波 · 轻微起伏')
    h=g.add(product(gate,rings),product(agitation,coarse,2.4))
    g.put(b.inputs['Height'],g.add(linked(b,'Height'),g.mul(h,.31),'门叶余波与充泄水起伏'))
    strength=g.add(g.mul(shore,.078),g.add(g.mul(agitation,.153),g.mul(trail,.085)))
    n=g.vec('ADD',b.outputs[0],g.vec('SCALE',chop,strength))
    rough=g.add(linked(end,1),g.add(g.mul(shore,.043),g.add(g.mul(agitation,.117),g.mul(trail,.056))))
    g.put(end.inputs[0],g.mix(linked(end),(.493,.622,.588,1.),g.mul(near,.41),'门尖涡流碎沫'))
    g.put(end.inputs[1],rough)
    g.put(end.inputs[2],g.vec('NORMALIZE',n))
    g.layout(end)


def apply(scene):
    """Only replace material overrides on 06. Do not touch shared mesh data."""
    slots=[]
    for o in scene.objects:
        for slot in o.material_slots:
            if slot.material and slot.material.name.startswith('双向 / '):
                if slot.material.get('cine_water'):continue
                if len(o.users_scene)!=1:raise ValueError('需要独立的 06 物体 '+o.name)
                slots.append(slot)
    if not slots:
        if scene.get('cine_water'):return
        raise ValueError('未找到 06 双向通航水域')
    mats={}
    groups={}
    for slot in slots:
        m=slot.material
        if m in mats:continue
        new=m.copy()
        new.name='双向 / 影视 · '+m.name[5:]
        new['cine_water']=True
        new['水面说明']='沿岸斜交短波、双桨掺气、门端扰动和充泄水波纹均为视觉近似。'
        node=next(n for n in new.node_tree.nodes if n.type=='GROUP')
        src=node.node_tree
        if src not in groups:
            waves=src.copy()
            waves.name='双向 · 岸边短波、桨后掺气与门端涡流'
            _upgrade(scene,waves)
            groups[src]=waves
        values=[v.default_value[:] if hasattr(v.default_value,'__len__') else v.default_value for v in node.inputs]
        node.node_tree=groups[src]
        for socket,val in zip(node.inputs,values):socket.default_value=val
        mats[m]=new
    for slot in slots:
        m=mats[slot.material]
        slot.link='OBJECT'
        slot.material=m
    scene['cine_water']='岸距图与行波叠加，尾迹随航速、艏向变化。门端涡纹跟随四扇门叶。仅示意表面扰动。'
    print('CINE WATER',len(slots),'slots',len(mats),'zones',len(groups),'groups',flush=True)
