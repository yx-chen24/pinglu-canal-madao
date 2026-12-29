"""Re-open and evaluate the 05 mesh, masks, height, valves and camera in Blender."""
import sys,bpy,json,hashlib
from pathlib import Path
from mathutils import Vector
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cycle_model import *
a=sys.argv[sys.argv.index('--')+1:]
out=Path(a[0]).resolve()
sc=next(s for s in bpy.data.scenes if s.name.startswith('05 '))
original=bpy.context.window.scene
assert original.name.startswith('01 ') and len(bpy.data.scenes)==6
assert sc.frame_end==END*30 and sc.render.fps==30 and sc.camera is not None
assert not [x.name for x in bpy.data.images if x.source=='FILE' and x.filepath and not x.packed_file]
assert not [o for o in sc.objects if o.type=='MESH' and not o.data.vertices]
bpy.context.window.scene=sc
model=Model()
slots=sorted(model.slots)
assert len(set(slots))==96 and len(model.ports)==6 and len(model.valves)==10
assert len({p.name for p in model.parts if p.motion.startswith('s')})==2
# Check actual evaluated slab holes and supports from their 05 cut layers.
def meshhit(ob,x,y,z):
    ok,co,_,_=ob.ray_cast(Vector((x,y,z)),Vector((0,0,-1)),distance=10)
    return round(co.z,4) if ok else None
for x,y in slots:
    i=1+int((x+141)/70.5)
    b=next(o for o in sc.objects if o.name.startswith('分区 %d · 支孔实切'%i))
    c=next(o for o in sc.objects if o.name.startswith('分区 %d · 消能盖板'%i))
    assert meshhit(b,x,y,30)==None and meshhit(b,x+.12,y,30)==25.
    assert meshhit(b,x-.105,y+2.49,30)==None and meshhit(b,x-.115,y,30)==25.
    assert meshhit(c,x,y,30)==26.
    ok,co,_,_=c.ray_cast(Vector((x+.58,y,24.5)),Vector((0,0,1)),distance=2.)
    assert ok and abs(co.z-25.45)<.0001
info=cs.verify()
motion=[o for o in sc.objects if o.get('cycle_motion')]
arrows=[o for o in sc.objects if 'epoch' in o]
assert len(arrows)==8
assert sum(o['cycle_motion'].startswith('v') for o in motion)==10
worst=0;shown=0
samples=sorted(set([1,END*30]+[round(t*30)+1 for t,*_ in SHOTS]+[round(s*30)+1+u for s,_ in cs.EVENTS for u in range(0,151,3)]+list(range(1,END*30+1,30))))
for f in samples:
    t=(f-1)/30
    k,u=cs.process(t)
    sc.frame_set(f)
    dg=bpy.context.evaluated_depsgraph_get()
    vis=[o for o in arrows if not o.evaluated_get(dg).hide_render]
    assert len(vis)==int(k!=0 and u>0),(f,vis,k,u)
    if vis:
        ar=vis[0].evaluated_get(dg)
        assert abs(ar.data.shape_keys.eval_time-(f-1)%30*10)<.02
        shown+=1
    for o in motion:
        m=o['cycle_motion'];e=o.evaluated_get(dg)
        if m.startswith('s') and int(m[1])!=int(t>=90):continue
        x,y,z,r,scale=pose(m,min(t,5399/30) if m.startswith('s') else t)
        # Blender does not evaluate off-camera objects hidden from both dependency graphs.
        # Check their actual stored curves, as well as the evaluated poses of visible objects.
        ad=o.animation_data
        bag=ad.action.layers[0].strips[0].channelbag(ad.action_slot)
        reference={'location':(x,y,z),'rotation_euler':(0,0,r),'scale':(1,scale,1)}
        error=max(abs(c.evaluate(f)-reference[c.data_path][c.array_index]) for c in bag.fcurves if c.data_path in reference)
        if not e.hide_viewport:
            error=max(error,(e.matrix_world.translation-Vector((x,y,z))).length,abs(e.scale.y-scale),abs(e.rotation_euler.z-r))
        worst=max(worst,error)
        assert error<.001,(f,m,error)
    at,az,el,width,_,i=camera(t)
    ec=sc.camera.evaluated_get(dg)
    assert abs(ec.data.ortho_scale-width)<.001
    ray=ec.matrix_world.to_quaternion()@Vector((0,0,-1050))
    assert (ec.matrix_world.translation+ray-Vector(at)).length<.002
info.update(sha256=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),pass_05=True,engineering_frames=6750,shots=len(SHOTS),
            geometry_frame_samples=len(samples),flow_frame_samples=shown,model_max_pose_delta=worst,apertures_raycast=len(slots),pool_ports_m=model.ports,
            inspection='几何、流向标记与水量模型一致性检查，非竣工或水动力核验')
out.write_text(json.dumps(info,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
print('PASS 05',worst,len(samples),flush=True)
if '--stills' in a:
    sc.render.resolution_percentage=75
    sc.render.image_settings.file_format='PNG'
    for f in (1126,3976,6076,6376):
        sc.frame_set(f);sc.render.filepath=str(out.parent/f'cut{f}.png')
        bpy.ops.render.render(scene=sc.name,write_still=True)
