"""Optional 01 lighting presets for the project launcher. No saves or time changes."""
import bpy
from mathutils import Vector

KEY='_madao_static_look'
SRC='_madao_static_source'
SLOTS='_madao_static_slots'
EXTRA='_madao_static_extra'
CHOICES=(('晨雾',83),('晴昼',840),('夕照',2300),('夜景',4866))
FRAMES=dict(CHOICES)

def curves(ad):
    # Blender 4.5 groups object and light data in separate action slots.
    bag=ad.action.layers[0].strips[0].channelbag(ad.action_slot)
    return bag.fcurves

def sample(source,dest,frame):
    """Evaluate only local channels on copies, without seeking the film."""
    ad=source.animation_data
    if not ad or not ad.action:return
    for fc in curves(ad):
        path,_,prop=fc.data_path.rpartition('.')
        owner=dest.path_resolve(path) if path else dest
        val=fc.evaluate(frame)
        a=getattr(owner,prop)
        if hasattr(a,'__len__'):a[fc.array_index]=val
        else:setattr(owner,prop,val)

def tagcopy(data):
    new=data.copy()
    new.name='01 · '+data.name
    new.animation_data_clear()
    new[SRC]=data
    if getattr(new,'node_tree',None):new.node_tree.animation_data_clear()
    return new

def slot_override(o,i,m):
    s=o.material_slots[i]
    if SLOTS not in o:o[SLOTS]={}
    o[SLOTS][str(i)]={'link':s.link,'prev':s.material,'temp':m}
    s.link='OBJECT'
    s.material=m

def setup(scene):
    film=next(s for s in bpy.data.scenes if s.name.startswith('06 ') and '时段' in s)
    sources={c.name:c for c in film.collection.children}
    lamps=sources['16  灯光 · 闸墙与船舶']
    green=sources['光影 · 岸坡草灌与丘陵次生林']
    team=sources['06 运维现场']
    sun=next(o for o in scene.objects if o.type=='LIGHT' and o.data.type=='SUN')
    ref=next(o for o in film.objects if o.type=='LIGHT' and o.data.type=='SUN')
    house=next((o.parent for o in scene.objects if '驾驶台 · 雷达及边灯' in o.name and o.parent),None)
    comp=scene.node_tree
    mix=comp.nodes['Mix'];atten=comp.nodes['Math'];out=comp.nodes['Composite']
    src=out.inputs[0].links[0].from_socket
    c=bpy.data.collections.new('01  电影光照 · 临时预览')
    scene[KEY]={'base':scene.world,'sun':sun,'olddata':sun.data,
                'angles':list(sun.rotation_euler),'haze':atten.inputs[1].default_value,
                'fog':list(mix.inputs[2].default_value),'extra':c,'look':'',
                'film':film,'ref':ref}
    state=scene[KEY]
    scene.collection.children.link(c)
    try:
        scene.world=tagcopy(film.world)
        sun.data=tagcopy(ref.data)
        gl=comp.nodes.new('CompositorNodeGlare')
        state['glare']=gl.name
        gl.label='01 · 灯光柔晕';gl.glare_type='FOG_GLOW';gl.quality='MEDIUM'
        gl.location=(out.location.x-25,out.location.y-230)
        for a in ('Threshold','Strength','Size','Smoothness'):
            gl.inputs[a].default_value=film.node_tree.nodes['Glare'].inputs[a].default_value
        comp.links.new(src,gl.inputs[0]);comp.links.new(gl.outputs[0],out.inputs[0])
        originals=list(scene.objects)
        lights={};mats={}
        def mat(m):
            if m not in mats:
                cp=tagcopy(m);mats[m]=cp
                if m.name.startswith('风化 06'):
                    grp=next(n for n in cp.node_tree.nodes if n.type=='GROUP' and '模板拼缝' in n.node_tree.name)
                    if 'wall' not in state:
                        wall=grp.node_tree.copy();wall.animation_data_clear();wall.name='01 · 静态闸墙湿痕'
                        next(n for n in wall.nodes if n.type=='VALUE' and '实时水位' in n.label).outputs[0].default_value=59.4
                        state['wall']=wall
                    grp.node_tree=state['wall']
            return mats[m]
        for cls,collection in [('岸坡',green),('检修',team),('灯光',lamps)]:
            group=bpy.data.collections.new('01 光影 · '+cls);group[EXTRA]=True;c.children.link(group)
            for orig in list(collection.all_objects):
                if cls=='岸坡' and '丛数' not in orig:continue
                if orig.parent and cls=='灯光' and not house:continue
                ob=orig.copy()
                ob[EXTRA]=True
                ob.animation_data_clear()
                ob.name='静景 · '+orig.name
                if ob.type=='LIGHT':
                    if orig.data not in lights:lights[orig.data]=tagcopy(orig.data)
                    ob.data=lights[orig.data]
                    if orig.parent:
                        ob.parent=house;ob.hide_viewport=ob.hide_render=False
                if cls=='检修':ob.data=orig.data.copy()
                group.objects.link(ob)
        byname={m.name.split(' | ',1)[1]:m for m in bpy.data.materials if m.name.startswith(('照明 06 | ','风化 06 | '))}
        for o in originals+list(c.all_objects):
            if o.type!='MESH':continue
            for i,sl in enumerate(o.material_slots):
                m=sl.material
                if not m:continue
                wanted=byname.get(m.name)
                if '高杆照明' in o.name and m.name=='建筑幕墙 · 蓝灰':wanted=byname.get('高杆灯')
                if m.name.startswith('照明 06 | '):wanted=m
                if wanted:slot_override(o,i,mat(wanted))
        state['mats']={str(j):v for j,v in enumerate(mats.values())}
        state['lights']={str(j):v for j,v in enumerate(lights.values())}
    except Exception:
        restore(scene)
        raise

def restore(scene):
    if KEY not in scene:return
    st=scene[KEY];sun=st['sun'];ct=scene.node_tree;group=st['extra']
    sun.rotation_euler=st['angles'];sun.data=st['olddata'];scene.world=st['base']
    ct.nodes['Mix'].inputs[2].default_value=st['fog']
    ct.nodes['Math'].inputs[1].default_value=st['haze']
    gl=ct.nodes.get(st.get('glare',''))
    if gl:
        if gl.inputs[0].is_linked:
            source=gl.inputs[0].links[0].from_socket
            for link in list(gl.outputs[0].links):ct.links.new(source,link.to_socket)
        ct.nodes.remove(gl)
    for o in list(scene.objects):
        if SLOTS not in o:continue
        for i,sl in o[SLOTS].items():
            j=int(i)
            if j>=len(o.material_slots):continue
            slot=o.material_slots[j]
            if slot.material!=sl['temp']:continue
            slot.link=sl['link']
            if slot.link=='OBJECT':slot.material=sl['prev']
        del o[SLOTS]
    # Only discard objects generated for this preview. Preserve additions.
    for ob in list(group.all_objects):
        if ob.get(EXTRA) and len(ob.users_collection)==1:
            bpy.data.objects.remove(ob,do_unlink=True)
    for child in list(group.children):
        if child.get(EXTRA) and not child.objects and not child.children:bpy.data.collections.remove(child)
    del scene[KEY]
    if not group.objects and not group.children:bpy.data.collections.remove(group)

def camera_mist(scene,code):
    if KEY not in scene:return
    look=scene[KEY]['look']
    if not look:return
    # Match fog to each static viewing distance. Keep close-ups clear.
    long=code in ('A','F','G','B','Y','Y2','X2')
    ref=scene[KEY]['film'].world
    f=5350 if long and look=='夜景' else FRAMES[look]
    sample(ref,scene.world,f)
    mi=scene.world.mist_settings
    if look=='晴昼':mi.depth=3100.
    elif look=='夕照':mi.depth=2650. if long or code=='W' else 2060.
    elif look=='夜景':mi.depth=2380. if long else 1620.
    if scene.camera:
        distance=(scene.camera.matrix_world.translation-Vector((0,0,48))).length
        if code in ('A','F','G'):mi.start=distance*({'晴昼':.83,'夕照':.75,'夜景':.72}.get(look,.64))
        elif code in ('W','X','Y3','Z'):mi.start=162. if look!='晨雾' else 100.
        elif long:mi.start=max(mi.start,distance*.32)
        elif look=='晨雾':mi.start=28.
        else:mi.start=min(mi.start,65.)

def apply(scene,look):
    if not scene.name.startswith('01 '):raise ValueError('请先回到 01 主场景。')
    if look=='原日光':
        restore(scene)
        return
    if look not in FRAMES:raise ValueError(look)
    if KEY not in scene:setup(scene)
    st=scene[KEY];film=st['film'];sun=st['sun']
    f=FRAMES[look];st['look']=look
    sample(st['ref'],sun,f);sample(st['ref'].data,sun.data,f)
    sample(film.world.node_tree,scene.world.node_tree,f)
    for d in st['lights'].values():sample(d[SRC],d,f)
    for m in st['mats'].values():sample(m[SRC].node_tree,m.node_tree,f)
    ct=scene.node_tree
    for fc in curves(film.node_tree.animation_data):
        path,_,prop=fc.data_path.replace('nodes["Glare"]','nodes["'+st['glare']+'"]').rpartition('.')
        owner=ct.path_resolve(path)
        if prop!='default_value':continue
        if hasattr(owner.default_value,'__len__'):owner.default_value[fc.array_index]=fc.evaluate(f)
        else:owner.default_value=fc.evaluate(f)
    if look=='晴昼':
        sky=scene.world.node_tree.nodes['Background'].inputs[1]
        sky.default_value*=1.25
        sun.data.energy*=1.08
        ct.nodes['Math'].inputs[1].default_value=.38
    elif look=='夜景':
        scene.world.node_tree.nodes['Background'].inputs[1].default_value*=1.43
        sun.data.energy*=1.34
        for lamp in st['lights'].values():lamp.energy*=1.22
    camera_mist(scene,scene.camera.name.split(' ')[0] if scene.camera else '')
