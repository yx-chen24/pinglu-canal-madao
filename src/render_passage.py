"""Native Cycles movie frames. Example: -P src/render_passage.py -- output/Madao.blend _通航制作/frames 1920 8 1 2700 1
Use --round-trip to render the 06 round trip instead, e.g. --round-trip --samples 3130 3826 4785 5311.
"""
from pathlib import Path
import bpy,sys,time,os
sys.dont_write_bytecode=True
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'src'))
from passage_timing import END
a=sys.argv[sys.argv.index('--')+1:]
file,folder,width,samples,start,stop,step=a[:7]
folder=root/folder
folder.mkdir(exist_ok=True,parents=True)
bpy.ops.wm.open_mainfile(filepath=str(root/file),use_scripts=False,load_ui=False)
prefix='06 ' if '--round-trip' in a else '04 '
sc=next(s for s in bpy.data.scenes if s.name.startswith(prefix))
bpy.context.window.scene=sc
if '--detail' in a:
    detail=a[a.index('--detail')+1]
    sc.camera=next(o for o in sc.objects if o.type=='CAMERA' and o.get('特写')==detail)
t0=time.monotonic()
pref=bpy.context.preferences.addons['cycles'].preferences
gpu=False
for name in ('OPTIX','CUDA','HIP','METAL','ONEAPI'):
    try:
        pref.compute_device_type=name;pref.get_devices()
        for d in pref.devices:
            d.use=d.type==name
            if d.use:print('DEVICE',name,d.name);gpu=True
        if gpu:break
    except (TypeError,RuntimeError):pass
sc.cycles.device='GPU' if gpu else 'CPU'
sc.cycles.denoiser='OPTIX' if name=='OPTIX' and '--oidn' not in a else 'OPENIMAGEDENOISE'
sc.cycles.samples=int(samples)
sc.cycles.max_bounces=3;sc.cycles.diffuse_bounces=1;sc.cycles.glossy_bounces=2
sc.cycles.use_denoising=True;sc.cycles.use_animated_seed=False
sc.cycles.denoising_input_passes='RGB_ALBEDO_NORMAL'
sc.cycles.sample_clamp_direct=9.;sc.cycles.sample_clamp_indirect=2.3
sc.render.use_persistent_data=True
sc.render.resolution_x=int(width);sc.render.resolution_y=round(int(width)*9/16)
sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=95 if '--round-trip' in a else 98
sc.render.image_settings.color_mode='RGB'
sc.render.filepath=str(folder/'lock_')
sc.render.use_overwrite='--resume' not in a
sc.frame_start=int(start);sc.frame_end=int(stop);sc.frame_step=int(step)
if '--quick' in a:
    for o in sc.objects:
        if 'count' in o:o.hide_render=True
        if o.type=='MESH':
            for m in o.modifiers:m.show_render=False
elif '--grass' not in a:
    for o in sc.objects:
        if 'count' in o and o.name.startswith('近岸坡草'):o.hide_render=True
if '--frustum' in a:
    # Keep a fixed set of trees over each cut. Include a wide margin for
    # canopy radius, shadows and nearby reflected banks. Render-time only.
    import numpy as np
    shots=[]
    for f in sorted({int(start),int(stop),*range(int(start),int(stop)+1,10)}):
        sc.frame_set(f)
        cam=sc.camera.evaluated_get(bpy.context.evaluated_depsgraph_get())
        if cam.matrix_world.translation.length<1.:
            raise RuntimeError('Camera has no evaluated world transform.')
        m=np.array(cam.matrix_world.inverted())
        shots.append((m,18./cam.data.lens))
    for o in sc.objects:
        if not o.name.startswith('常绿阔叶 ') or not o.get('count'):continue
        me=o.data
        arr=np.empty((len(me.vertices),3),np.float32)
        me.vertices.foreach_get('co',arr.ravel())
        visible=np.zeros(len(arr),bool)
        for m,ratio in shots:
            x,y,z=arr.T
            def coord(i):
                return m[i,0]*x+m[i,1]*y+m[i,2]*z+m[i,3]
            ext=ratio*(-coord(2)+45.)*1.17
            visible|=(np.abs(coord(0))<=ext+58.)&(np.abs(coord(1))<=ext*.5625+58.)
        if not np.any(visible):
            o.hide_render=True
            continue
        new=bpy.data.meshes.new('镜内 '+o.name)
        new.from_pydata(arr[visible].tolist(),[],[])
        for attr in ('yaw','size'):
            values=np.empty(len(arr),np.float32)
            me.attributes[attr].data.foreach_get('value',values)
            new.attributes.new(attr,'FLOAT','POINT').data.foreach_set('value',values[visible])
        new.update();o.data=new
    sc.frame_set(int(start))
if '--section' in a:
    for o in sc.objects:
        if o.type=='MESH' and not any(c.name.startswith('12 动态横剖') for c in o.users_collection):o.hide_render=True
if '--no-mist' in a:sc.render.use_compositing=False
if '--film' in a:
    import cine_edit
    cine_edit.render(sc,folder,int(step))
elif '--cine-stills' in a:
    orig=sc.camera
    for tag in a[a.index('--cine-stills')+1:]:
        code,_,extra=tag.partition('+')
        sc.camera=next(o for o in sc.objects if o.type=='CAMERA' and o.get('特写')==extra) if extra else orig
        sc.frame_set(int(code));sc.render.filepath=str(folder/('lock_'+tag+'.jpg'))
        bpy.ops.render.render(scene=sc.name,write_still=True)
elif '--samples' in a:
    for f in a[a.index('--samples')+1:]:
        sc.frame_set(int(f));sc.render.filepath=str(folder/('lock_%04d.jpg'%int(f)))
        bpy.ops.render.render(scene=sc.name,write_still=True)
else:bpy.ops.render.render(scene=sc.name,animation=True)
print('MOVIE frames',start,stop,step,'took',time.monotonic()-t0,'sec',flush=True)
