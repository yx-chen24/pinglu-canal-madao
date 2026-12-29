"""马道枢纽一线双向通航，独立外景 06。调用 build()，不保存、不修改原有场景。
全部动画烘焙为 Blender 原生关键帧。闭合水量循环由 cycle_state.levels 提供。
通航时间经压缩，换船的剪辑点省略了船舶在引航道交会、调度和待闸的时间。
"""
from pathlib import Path
import sys
import math
import bpy
from mathutils import Vector

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from passage_timing import frame, FPS, TIMES, SHOTS, lens, ship_x
from cycle_state import levels

END = frame(180)-1
JOIN = frame(90)
CUTS = [(38.4, 50.65), (125., 140.)]
UP_SHOTS = [
    (90.,'17　下游来船 · 上行'), (94.,'18　下闸门迎船'),
    (100.,'19　驶近交通桥'), (105.65,'20　通过下闸首'),
    (111.5,'21　驶入闸室'), (118.,'22　下闸门合拢'),
    (125.,'23　三级至一级池回灌'), (140.,'24　上游补水'),
    (145.4,'25　上闸门开启'), (150.7,'26　驶向上闸首'),
    (155.3,'27　越过上闸首'), (160.2,'28　驶入上游'),
    (164.6,'29　关闭上闸门'), (170.2,'30　上游引航道'),
    (173.5,'31　回望马道'),
]
SHOTS_ALL = SHOTS + UP_SHOTS
GATES = {}
for side in ('up', 'down'):
    a,b = TIMES[side+'_open']
    c,d = TIMES[side+'_close']
    GATES[side] = ((a,b,c,d), tuple(END+2-f for f in (d,c,b,a)))


def position(t):
    return ship_x(t if t<90 else 180-t)


def wake(t):
    # Derivative of travel distance in the forward direction, followed by a
    # short persistence tail after deceleration. Both legs run forward in time.
    start, stop = (0., 90.) if t<90 else (90., 180.)
    sign = 1. if t<90 else -1.
    def speed(a,b):
        def x(u): return ship_x(u if t<90 else 180-u)
        return sign*(x(b)-x(a))/(b-a)
    v = speed(max(start,t-.09), min(stop,t+.09))
    past = speed(max(start,t-1.25),t) if t>start else v
    return max(0., min(1., (.72*v + .28*max(v,past))/26.))


def camera_pose(t,h):
    if t<90: return lens(t,h)
    i = max(j for j,(s,_) in enumerate(UP_SHOTS) if frame(s)<=frame(t))
    a = UP_SHOTS[i][0]
    b = UP_SHOTS[i+1][0] if i+1<len(UP_SHOTS) else 180.
    f = min(1.,max(0.,(t-a)/(b-a)))
    x = position(t)
    k = i+17
    if k==17:return (x+148,-72+30*f,123-22*f),(x-22,37,40),38.
    if k==18:return (253-8*f,37+6*f,49+5*f),(175,37,50),35.
    if k==19:return (x+131,104-26*f,113-11*f),(x-7,37,41),35.
    if k==20:return (200-40*f,-20+8*f,224-14*f),(215-70*f,38,46),39.
    if k==21:return (x-116,47,79+8*f),(x+8,37,43),31.
    if k==22:return (102-6*f,35,58+5*f),(176,37,50),32.
    if k==23:return (8143,86,1099.),(7100,86,1042.),186.
    if k==24:return (55+18*f,-15-9*f,107+10*f),(3,37,h+2),30.
    if k==25:return (-115+12*f,46-5*f,90+10*f),(-168,37,63),36.
    if k==26:return (x+115,0+12*f,96+14*f),(x+4,37,67),34.
    if k==27:return (-121-60*f,-71+19*f,211+18*f),(-110-69*f,37,61),34.
    if k==28:return (x+107,117-9*f,123+21*f),(x+8,37,67),39.
    if k==29:return (-74-18*f,45-18*f,105+18*f),(-169,37,63),38.
    if k==30:return (x-114,-13-25*f,110+10*f),(x+17,37,68),32.
    return (-570-300*f,-144-150*f,245+154*f),(x*.59,30,54),37.


def _series(owner,path,points,index=-1,mode='LINEAR'):
    """Write a single scalar F-curve efficiently, including keyframe handles."""
    a,b = points[0]
    owner.keyframe_insert(data_path=path,index=index,frame=a)
    # Blender 4.5 may group an object's action and its shape keys in two
    # slots. The legacy action.fcurves view exposes just the first slot.
    ad=owner.animation_data
    bag=ad.action.layers[0].strips[0].channelbag(ad.action_slot)
    fc=bag.fcurves.find(path,index=max(0,index))
    keys = fc.keyframe_points
    keys.add(len(points)-1)
    keys.foreach_set('co',[q for p in points for q in p])
    for i,k in enumerate(keys):
        k.interpolation=mode
        if mode=='BEZIER':
            # Keep the plateau absolutely still. Smooth cubic valve motion.
            x,y = points[i]
            k.handle_left_type=k.handle_right_type='FREE'
            k.handle_left=(x-(x-points[i-1][0])/3 if i else x-1,y)
            k.handle_right=(x+(points[i+1][0]-x)/3 if i+1<len(points) else x+1,y)
    fc.update()


def _xyz(owner,path,samples):
    for i in range(len(samples[0][1])):
        _series(owner,path,[(f,v[i]) for f,v in samples],i)


def _visibility(o,periods):
    points = {1:True}
    for a,b in periods:
        points[frame(a)] = False
        if b<180: points[frame(b)] = True
    for path in ('hide_render','hide_viewport'):
        _series(o,path,sorted(points.items()),mode='CONSTANT')


def _copy(src):
    sc = src.copy()
    sc.name = '06 ｜一线通航 · 下行与上行'
    sc.camera = None
    for c in list(sc.collection.children):sc.collection.children.unlink(c)
    for o in list(sc.collection.objects):sc.collection.objects.unlink(o)
    sc.world = src.world.copy()
    sc.world.animation_data_clear()
    sc.world.name = '通航循环 · 日光与天光'
    if sc.node_tree:
        for n in sc.node_tree.nodes:
            if n.type=='R_LAYERS': n.scene=sc
    objects = {}
    def branch(a,b):
        for srcob in a.objects:
            if srcob not in objects:
                obj=srcob.copy()
                obj.animation_data_clear()
                if srcob.type=='CAMERA':
                    obj.data=srcob.data.copy()
                    obj.data.animation_data_clear()
                if 'passage_water_index' in srcob:
                    obj.data=srcob.data.copy()
                    assert obj.data.shape_keys!=srcob.data.shape_keys
                    obj.data.shape_keys.animation_data_clear()
                objects[srcob]=obj
            b.objects.link(objects[srcob])
        for child in a.children:
            c=bpy.data.collections.new(child.name)
            b.children.link(c)
            branch(child,c)
    branch(src.collection,sc.collection)
    for old,new in objects.items():
        if old.parent: new.parent=objects[old.parent]
        for co in new.constraints:
            if getattr(co,'target',None) in objects:co.target=objects[co.target]
    sc.camera=objects[src.camera]
    sc.camera.name='双向通航 · 分镜相机'
    return sc,objects


def _paint():
    colors={'船壳':'10504D','防污漆':'9B3E25','防滑甲板':'596760','面漆':'F5EACB','机房':'CCD8C6'}
    palette=['CF892A','096965','E8D5AA','AD633B','E4AC43','205C64',
             '3B8076','839297','AC643A','5E7163','E0D2B8','11766B']
    for i,hexcol in enumerate(palette):
        colors['箱 %02d'%i]=hexcol
        colors['箱顶 %02d'%i]=''.join('%02x'%min(255,int(hexcol[j:j+2],16)+16) for j in (0,2,4))
    mats={}
    for k,code in colors.items():
        original=bpy.data.materials['船 | '+k]
        m=original.copy()
        m.name='上行船 | '+k
        srgb=[int(code[j:j+2],16)/255 for j in (0,2,4)]
        lin=tuple(v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in srgb)+(1.,)
        m.diffuse_color=lin
        bs=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        bs.inputs['Base Color'].default_value=lin
        mats[original]=m
    return mats


def _assign(objects,mats):
    # Per-object overrides keep reused mesh material slots unchanged in 01–04.
    for obj in objects:
        if obj.type!='MESH':continue
        for slot in obj.material_slots:
            m=mats.get(slot.material)
            if m is not None:
                slot.link='OBJECT'
                slot.material=m


def _signals_and_wind(sc,objects):
    replacements={}
    wave=None
    for m in list(bpy.data.materials):
        if m.name.startswith('通航 / '):
            mat=m.copy()
            mat.name='双向 / '+m.name[5:]
            node=next(n for n in mat.node_tree.nodes if n.type=='GROUP')
            if wave is None:
                wave=node.node_tree.copy()
                wave.name='双向 · 船首浪、螺旋桨尾迹和风波'
                # In passage_wakes the wake uses the raft's object coordinates.
                # Rotating the raft reverses only X/Y, preserving the Z amplitude.
                for n in wave.nodes:
                    if n.type=='TEX_COORD' and n.object in objects:n.object=objects[n.object]
            values=[v.default_value[:] if hasattr(v.default_value,'__len__') else v.default_value for v in node.inputs]
            node.node_tree=wave
            for v,val in zip(node.inputs,values):v.default_value=val
            replacements[m]=mat
        if m.name.startswith('通航演示 · ') and '状态灯' in m.name:
            side='up' if '上闸首' in m.name else 'down'
            mat=m.copy()
            mat.name='双向 · '+m.name.split(' · ')[1]
            bs=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
            mat.animation_data_clear()
            mat.node_tree.animation_data_clear()
            for a,b,c,d in GATES[side]:
                for fr,col in ((b-1,(.97,.026,.006,1.)),(b,(.017,.87,.142,1.)),
                               (c-1,(.017,.87,.142,1.)),(c,(.97,.026,.006,1.))):
                    for sock in (bs.inputs['Base Color'],bs.inputs['Emission Color']):
                        sock.default_value=col
                        sock.keyframe_insert('default_value',frame=fr)
                    mat.diffuse_color=col
                    mat.keyframe_insert('diffuse_color',frame=fr)
            for owner in (mat,mat.node_tree):
                for fc in owner.animation_data.action.fcurves:
                    for key in fc.keyframe_points:key.interpolation='CONSTANT'
            replacements[m]=mat
    _assign(sc.objects,replacements)
    assert len([n for n in wave.nodes if n.type=='TEX_COORD' and n.object in objects.values()])>=2


def _vessels(sc,down,section,paint,heights):
    # Separate model instances, heading and colour. The actual exchange of
    # traffic in the approach channel occurs between two shots, off screen.
    for base,cut in ((down,False),(section,True)):
        children=list(base.children)
        up=base.copy()
        up.name='剖段 · 上行船高程' if cut else '上行船 · 95 m · 下游来船'
        col=base.users_collection[0]
        col.objects.link(up)
        up.rotation_euler.z+=math.pi
        if not cut:
            up['passage_ship']=False
            up['cycle_up_ship']=True
            base['cycle_down_ship']=True
            base.name='下行船 · 95 m · 上游来船'
        else:
            base['cycle_down_section']=True
            up['cycle_up_section']=True
        upper_parts=[]
        for part in children:
            new=part.copy()
            new.name=('横剖上行 / ' if cut else '上行 / ')+part.name.split('船 | ')[-1]
            new.parent=up
            col.objects.link(new)
            upper_parts.append(new)
        _assign(upper_parts,paint)
        for root,parts,interval in ((base,children,[CUTS[0]] if cut else [(0.,90.)]),
                                    (up,upper_parts,[CUTS[1]] if cut else [(90.,180.)])):
            if cut:
                _series(root,'location',heights,2)
            else:
                bounds=(1,JOIN-1) if root==base else (JOIN,END)
                # Bake X and Z independently. The vertical position always
                # matches the water datum, even at subframes.
                _series(root,'location',[(f,position((f-1)/FPS)) for f in range(bounds[0],bounds[1]+1)],0)
                _series(root,'location',heights,2)
            for o in [root]+parts:_visibility(o,interval)


def _camera(sc):
    points=[]
    last=None
    bounds={frame(t)+i for t,_ in SHOTS_ALL for i in (-1,0)}
    for f in sorted(({1,END,*range(1,END,3)}|bounds)-{0}):
        t=(f-1)/FPS
        pos,at,mm=camera_pose(t,levels(t)[0])
        q=(Vector(at)-Vector(pos)).to_track_quat('-Z','Y')
        if last is not None and q.dot(last)<0:q.negate()
        last=q.copy()
        points.append((f,pos,q,mm))
    cam=sc.camera
    cam.rotation_mode='QUATERNION'
    _xyz(cam,'location',[(f,p) for f,p,q,m in points])
    _xyz(cam,'rotation_quaternion',[(f,q) for f,p,q,m in points])
    _series(cam.data,'lens',[(f,m) for f,p,q,m in points])
    mist=sc.world.mist_settings
    for t,h in ((0.,470.),(38.4,2400.),(50.65,470.),(86.1,905.),
                (90.,470.),(125.,2400.),(140.,470.),(173.5,905.)):
        mist.start=h
        mist.keyframe_insert('start',frame=frame(t))
    for fc in sc.world.animation_data.action.fcurves:
        for k in fc.keyframe_points:k.interpolation='CONSTANT'


def build():
    src=next(s for s in bpy.data.scenes if s.name.startswith('04 '))
    if any(s.name.startswith('06 ') for s in bpy.data.scenes):
        raise RuntimeError('已有 06，跳过重建以保留已有编辑。')
    sc,objects=_copy(src)
    sc.frame_start=1
    sc.frame_end=END
    sc.frame_step=1
    sc.render.fps=FPS
    sc.render.filepath='//双向过闸序列/双向_'
    sc.timeline_markers.clear()
    sc['镜头说明']='一线下行 1–2700 帧。上行 2701–5400 帧。30 帧/秒，31 个镜头。'
    sc['水面']='闸室 62.10 → 35.00 → 62.10 m。下行依次向Ⅰ、Ⅱ、Ⅲ池和下游放水，上行依次由Ⅲ、Ⅱ、Ⅰ池回水，最后由上游补水。'
    sc['示意水位']='一线上下游起止水位 62.10、35.00 m，二线固定 38.20 m。'
    sc['演示假设']='水量来自简化库容曲线。两船不同涂装，90 秒为换船剪辑点，省略引航道交会、调度与等待。航速、闸门时序和行波为示意。'
    sc['剖面']='38.4–50.65 秒、125–140 秒切入水位同步的横剖面。隐藏的模型在独立基座上。'
    for t,title in SHOTS_ALL:sc.timeline_markers.new(title,frame=frame(t))
    for t,title in [(35,'Ⅰ池蓄水'),(40,'Ⅱ池蓄水'),(45,'Ⅲ池蓄水'),(50,'泄往下游'),
                    (125,'Ⅲ池回灌'),(130,'Ⅱ池回灌'),(135,'Ⅰ池回灌'),(140,'上游补水')]:
        sc.timeline_markers.new('→ '+title,frame=frame(t))
    fw=[f for a in (35,125) for f in range(frame(a),frame(a+20)+1)]
    states=[(f,levels((f-1)/FPS)) for f in fw]
    heights=[(f,z[0]) for f,z in states]
    ship=next(b for a,b in objects.items() if a.get('passage_ship'))
    section=next(b for a,b in objects.items() if a.name.startswith('剖段 · 船体高程'))
    _signals_and_wind(sc,objects)
    for old,o in objects.items():
        if o.get('passage_level'):_series(o,'location',heights,2)
        if o.get('passage_chamber'):_series(o,'location',[(f,z-59.4) for f,z in heights],2)
        if 'passage_water_index' in o:
            idx=o['passage_water_index']
            keys=o.data.shape_keys
            v0,v1=levels(0.)[idx],levels(90.)[idx]
            values=[(f,min(1.,max(0.,(z[idx]-v0)/(v1-v0)))) for f,z in states]
            _series(keys,keys.key_blocks[1].path_from_id('value'),values)
        if old.get('passage_leaf'):
            side=old['passage_leaf'].split('_')[0]
            angle=old.animation_data.action.fcurves[0].keyframe_points[1].co.y
            points=[(f,y) for beat in GATES[side] for f,y in zip(beat,(0.,angle,angle,0.))]
            _series(o,'rotation_euler',points,2,'BEZIER')
        if old.name.startswith('风波传播'):
            t=(END-1)/FPS
            _xyz(o,'location',[(1,(0.,0.,0.)),(END,(t,t*.31,0.))])
        if old.name.startswith('艉流'):
            o['cycle_wake']=True
            _xyz(o,'location',[(f,(position((f-1)/FPS),37.,wake((f-1)/FPS))) for f in range(1,END+1)])
            _series(o,'rotation_euler',[(1,0.),(JOIN,math.pi)],2,'CONSTANT')
        if old.name.startswith(('动态剖段 /','剖面背景')):
            _visibility(o,CUTS)
            if old.name.startswith('剖面背景'):o['cycle_back']=True
    _vessels(sc,ship,section,_paint(),heights)
    _camera(sc)
    sc.frame_set(1)
    print('CYCLE SURFACE READY',sc.name,len(sc.objects),flush=True)
    return sc


if __name__=='__main__':
    out=Path(sys.argv[sys.argv.index('--')+1]).resolve()
    if out.exists() or out.suffix.lower()!='.blend':
        raise FileExistsError('请指定尚不存在的 .blend 输出文件')
    out.parent.mkdir(parents=True,exist_ok=True)
    build()
    bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=False)
