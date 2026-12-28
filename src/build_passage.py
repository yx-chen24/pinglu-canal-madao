"""Attach a self-contained transit scene to an existing 01/02/03 Madao file.
Run in Blender 4.5 background mode. Store a staged file, never overwrite edits.
"""
from pathlib import Path
import sys,math,os,time,hashlib
import bpy
from mathutils import Vector
R=Path(__file__).resolve().parents[1]
sys.dont_write_bytecode=True
sys.path.insert(0,str(R/'src'))
from passage_timing import frame,FPS,END,TIMES,SHOTS,ship_x,lens,weight
from passage_water import levels,STAGES

def by_title(sc,prefix):
    return next(o for o in sc.objects if o.name.startswith(prefix))

def linear(item):
    ad=item.animation_data
    if ad and ad.action:
        for curve in ad.action.fcurves:
            for k in curve.keyframe_points:k.interpolation='LINEAR'
            curve.update()

def collection(root,title):
    sub=bpy.data.collections.new(title)
    root.children.link(sub)
    return sub

def clone(original):
    sc=original.copy()
    sc.name='04 ｜一线通航 · 下行演示'
    sc.camera=None
    for child in list(sc.collection.children):sc.collection.children.unlink(child)
    for ob in list(sc.collection.objects):sc.collection.objects.unlink(ob)
    sc.world=original.world.copy()
    sc.world.name='日光与天光 · 通航'
    sc.world.mist_settings.start=425.
    sc.world.mist_settings.depth=3150.
    if sc.node_tree:
        for n in sc.node_tree.nodes:
            if n.type=='R_LAYERS':n.scene=sc
    cache={}
    def rec(old,new):
        for o in old.objects:
            if o.type=='CAMERA':continue
            if o not in cache:
                b=cache[o]=o.copy()
                # Object transforms are independent. Static hills, buildings,
                # vehicles and vessel geometry remain shared to keep one project.
                if o.type=='MESH' and (o.name.startswith(('中墩 · 40','底板及','消落带','浮式系船','闸墙 · 镶嵌','闸首','人字门','闸室 · ','省水池 ','上游门槛','下游门槛'))
                  or any(c.name.startswith(('上闸首','下闸首','08 各分区水面')) or '一线' in c.name or '人字门' in c.name for c in o.users_collection)):
                    b.data=o.data.copy()
            new.objects.link(cache[o])
        for ch in old.children:
            rec(ch,collection(new,ch.name))
    rec(original.collection,sc.collection)
    for o,b in cache.items():
        if o.parent:b.parent=cache[o.parent]
    bpy.context.window.scene=sc
    bpy.context.view_layer.update()
    return sc

def setup(sc):
    sc.frame_start=1;sc.frame_end=END;sc.frame_step=1
    sc.render.engine='CYCLES'
    sc.render.fps=FPS;sc.render.fps_base=1
    sc.render.resolution_x=1920;sc.render.resolution_y=1080;sc.render.resolution_percentage=100
    sc.render.pixel_aspect_x=sc.render.pixel_aspect_y=1
    sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB'
    sc.render.filepath='//通航序列/过闸_'
    sc.render.use_persistent_data=True
    sc.cycles.samples=24;sc.cycles.preview_samples=12
    sc.cycles.device='GPU';sc.cycles.use_denoising=True;sc.cycles.denoiser='OPENIMAGEDENOISE'
    sc.cycles.max_bounces=4;sc.cycles.use_animated_seed=False
    sc.sync_mode='FRAME_DROP'
    sc['镜头说明']='30 帧/秒，共 2700 帧。依时间标记分镜。切换到实体材质色可流畅预演，最终画面请用配套视频。'
    sc['水面']='闸室起始 62.10 m，终止 35.00 m。两道门关闭后依次向三级池及下游泄水。水位随模型估算的水量平衡变化。'
    sc['示意水位']='一线 62.10 → 35.00 m，二线固定 38.20 m。'
    sc['演示假设']='下行时间压缩，航速、开门行程及门龛是演示取值，不可用于通航操作。水面以行波和尾流着色近似。'
    sc['剖面']='约 38 至 51 秒切至 02 场景派生的动态实体剖段。独立置于场景外，水位取自主场景同一时刻。'
    sc.timeline_markers.clear()
    for t,title in SHOTS:sc.timeline_markers.new(title,frame=frame(t))
    for a,b,d in STAGES:sc.timeline_markers.new('→ '+d,frame=frame(a))
    sc.frame_set(1)

def animate_water(o,index,section=False):
    # Shape key displaces top vertices only. The middle pool also follows
    # the 1:1.5 bank. The lower chamfers and pool floor never move.
    h=max(v.co.z for v in o.data.vertices)
    basis=o.shape_key_add(name='基准')
    key=o.shape_key_add(name='蓄水至高位' if index else '降至下游')
    h0=levels(0.)[index];h1=levels(90.)[index]
    for v,p,k in zip(o.data.vertices,basis.data,key.data):
        if v.co.z<h-.002:continue
        for dst,height in ((p,h0),(k,h1)):
            dst.co.z=height
            if index==2 and v.co.y>140:dst.co.y=155.5+1.5*(height-43.6)
        v.co=p.co
    for f in range(frame(35),frame(55)+1,3):
        key.value=min(1.,max(0.,(levels((f-1)/FPS)[index]-h0)/(h1-h0)))
        key.keyframe_insert('value',frame=f)
    linear(o.data.shape_keys)
    o['passage_water_index']=index
    o['passage_section']=section

def controls(sc,rig):
    level=bpy.data.objects.new('过闸 · 水位基准',None)
    level['passage_level']=True;level.empty_display_size=2.
    rig.objects.link(level)
    ship=by_title(sc,'内河集装箱船')
    ship['passage_ship']=True
    chamber=by_title(sc,'闸室 · 一线')
    chamber['passage_chamber']=True
    for f in range(frame(35),frame(55)+1,3):
        h=levels((f-1)/FPS)[0]
        level.location.z=h;level.keyframe_insert('location',index=2,frame=f)
        chamber.location.z=h-59.4;chamber.keyframe_insert('location',index=2,frame=f)
    linear(chamber);linear(level)
    for f in list(range(1,END,3))+[END]:
        t=(f-1)/FPS
        ship.location=(ship_x(t),37.,levels(t)[0])
        ship.keyframe_insert('location',frame=f)
    linear(ship)
    for i,symbol in enumerate(('Ⅰ','Ⅱ','Ⅲ'),1):
        animate_water(by_title(sc,'省水池 '+symbol+' · 一线'),i)
    sc.frame_set(1)
    return ship,level

def cutaway(sc,ship,rig):
    """A real moving section, independent of the original measured still E."""
    src=next(s for s in bpy.data.scenes if s.name.startswith('02 '))
    off=Vector((7100,0,0))
    panel=collection(sc.collection,'12 动态横剖 · 对应机位 09')
    swatch=bpy.data.materials.new('剖段 · 碧色连续水体')
    swatch.diffuse_color=(.03,.53,.59,1.); swatch.use_nodes=True
    bs=swatch.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=(.018,.38,.456,1.)
    bs.inputs['Emission Color'].default_value=(.015,.31,.45,1.)
    bs.inputs['Emission Strength'].default_value=.43
    bs.inputs['Roughness'].default_value=.38
    for o in src.objects:
        if o.type!='MESH' or not o.name.startswith('剖段 /'):continue
        q=o.copy();panel.objects.link(q);q.location+=off;q.name='动态'+o.name
        names=('闸室水体','省水池 Ⅰ','省水池 Ⅱ','省水池 Ⅲ')
        idx=next((i for i,name in enumerate(names) if name in o.name),-1)
        if idx>=0:
            q.data=o.data.copy()
            q.data.materials[0]=swatch
            animate_water(q,idx,True)
    # A ship silhouette at true scale viewed from the bow. The front of the
    # hull stays behind the chamber cut; it cannot occlude the water section.
    side=bpy.data.objects.new('剖段 · 船体高程',None);panel.objects.link(side)
    side.rotation_euler=ship.rotation_euler
    for ob in list(ship.children):
        q=ob.copy();q.parent=side;panel.objects.link(q)
        q.name='横剖 / '+ob.name
    for f in range(frame(35),frame(55)+1,3):
        side.location=(7068.,37.,levels((f-1)/FPS)[0])
        side.keyframe_insert('location',frame=f)
    linear(side)
    bg=bpy.data.materials.new('横剖底色 · 墨蓝')
    bg.diffuse_color=(.023,.061,.085,1.)
    bg.use_nodes=True
    tn=bg.node_tree
    tn.nodes.clear()
    em=tn.nodes.new('ShaderNodeEmission');em.inputs['Color'].default_value=(.014,.036,.054,1)
    tn.links.new(em.outputs[0],tn.nodes.new('ShaderNodeOutputMaterial').inputs[0])
    mat=bpy.data.meshes.new('剖面背景')
    mat.from_pydata([(6990,-170,-105),(6990,370,-105),(6990,370,210),(6990,-170,210)],[],[(0,1,2,3)])
    mat.materials.append(bg)
    back=bpy.data.objects.new('剖面背景',mat);panel.objects.link(back)
    back.visible_shadow=False;back.visible_glossy=False;back.visible_diffuse=False
    # Keep the cutaway out of the background in every exterior shot.
    mount=bpy.data.objects.new('横剖演示 · 独立基座',None)
    rig.objects.link(mount);mount.location.z=1000.
    for o in panel.objects:
        if not o.parent:o.parent=mount
        for f,hidden in [(1,True),(frame(38.4),False),(frame(50.65),True)]:
            o.hide_render=hidden;o.keyframe_insert('hide_render',frame=f)
            o.hide_viewport=hidden;o.keyframe_insert('hide_viewport',frame=f)
    return panel

def camera(sc,rig):
    data=bpy.data.cameras.new('通航镜头 · 35 mm 画幅')
    data.clip_start=.14;data.clip_end=13400.;data.sensor_width=36.;data.sensor_fit='HORIZONTAL'
    cam=bpy.data.objects.new('过闸演示 · 分镜相机',data)
    rig.objects.link(cam);cam['passage_camera']=True
    sc.camera=cam
    # Sample trajectories with extra keys at shot boundaries. Avoid a
    # quaternion sign flip when changing from an aft to a forward view.
    cam.rotation_mode='QUATERNION'
    frames={1,END,*range(1,END,5)}
    for t,_ in SHOTS:frames.update((frame(t)-1,frame(t)))
    previous=None
    for f in sorted(frames-{0}):
        t=(f-1)/FPS
        xyz,at,mm=lens(t,levels(t)[0])
        q=(Vector(at)-Vector(xyz)).to_track_quat('-Z','Y')
        if previous is not None and q.dot(previous)<0:q.negate()
        previous=q.copy()
        cam.location=xyz;cam.rotation_quaternion=q;data.lens=mm
        cam.keyframe_insert('location',frame=f)
        cam.keyframe_insert('rotation_quaternion',frame=f)
        data.keyframe_insert('lens',frame=f)
    linear(cam);linear(data)
    # No aerial perspective on the independent cross section.
    for t,h in ((0.,470.),(38.4,2400.),(50.65,470.),(86.1,905.)):
        sc.world.mist_settings.start=h
        sc.world.mist_settings.keyframe_insert('start',frame=frame(t))
    for f in sc.world.animation_data.action.fcurves:
        for k in f.keyframe_points:k.interpolation='CONSTANT'
    return cam

def main():
    source=R/'output/Madao.blend'
    dest=R/'_通航制作'/'Madao.blend'
    dest.parent.mkdir(exist_ok=True)
    bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=True,use_scripts=False)
    attach()
    bpy.context.preferences.filepaths.save_version=0
    if '--look' in sys.argv:dest=dest.with_name('pilot.blend')
    bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,relative_remap=False)

def attach():
    base=next(s for s in bpy.data.scenes if s.name.startswith('01 '))
    if any(s.name.startswith('04 ') for s in bpy.data.scenes):
        raise RuntimeError('本工程已经包含动画，重建请从尚未添加动画的源工程运行。')
    original_cam=base.camera
    views=[a.spaces.active for a in bpy.context.window.screen.areas
           if a.type=='VIEW_3D' and a.spaces.active.region_3d.view_perspective=='CAMERA']
    sc=clone(base);setup(sc)
    rig=collection(sc.collection,'10 通航控制 · 动画与镜头')
    ship,level=controls(sc,rig)
    import passage_bollards
    passage_bollards.install(sc,level)
    if '--look' not in sys.argv:
        import passage_gates
        passage_gates.install(sc,TIMES)
    from canal_water import ZONES
    for o in sc.objects:
        if o.get('passage_chamber') or o.get('passage_slot_water') or o.get('passage_pockets'):
            for idx,m in enumerate(o.data.materials):
                if m.name==ZONES['lock'][0]:
                    o.data.materials[idx]=bpy.data.materials[ZONES['channel'][0]]
    import passage_wakes
    passage_wakes.install(sc,rig,linear)
    cutaway(sc,ship,rig)
    camera(sc,rig)
    sc.frame_set(1)
    bpy.context.window.scene=base
    base.camera=original_cam
    # Selecting a newly cloned scene while it has no camera implicitly exits
    # camera view. Preserve the stored opening pose in the original workspace.
    for space in views:
        space.camera=original_cam
        space.region_3d.view_perspective='CAMERA'
    bpy.context.view_layer.update()
    text=next(t for t in bpy.data.texts if t.name.startswith('使用说明'))
    text.write('\n04 一线通航 · 下行演示。时间轴 1 至 2700 帧，30 fps。通过「核对视角 → 过闸演示」查看。按空格播放或暂停。\n讲解视频在 output 目录，含水位图注。动画以原理演示为目的，时间经压缩。\n')
    print('TRANSIT READY',len(sc.objects),len(bpy.data.actions),flush=True)
    return sc
if __name__=='__main__':main()
