"""Verify Blender animation geometry, camera cuts and gate/water sequencing."""
from pathlib import Path
import bpy,sys,json,hashlib
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from mathutils import Vector
from passage_timing import SHOTS,TIMES,frame,FPS,END,lens
from passage_water import levels,check
out=Path(sys.argv[sys.argv.index('--')+1])
sc=next(s for s in bpy.data.scenes if s.name.startswith('04 '))
bpy.context.window.scene=sc
assert all(sc.timeline_markers.get(title).frame==frame(t) for t,title in SHOTS)
water=[o for o in sc.objects if 'passage_water_index' in o]
assert len(water)==7
flags={o['passage_leaf']:o for o in sc.objects if 'passage_leaf' in o}
assert len(flags)==4
section=next(o for o in sc.objects if o.name.startswith('剖段 · 船体高程'))
back=next(o for o in sc.objects if o.name=='剖面背景')
level=next(o for o in sc.objects if o.get('passage_level'))
max_gap=0.
errors={}
hold=[]
checks=0
minray=1e9
target_frames={frame(t)+delta for t,_ in SHOTS for delta in (-1,0,1)}
for f in sorted((target_frames|set(range(frame(35),frame(55)+1))|set(range(1,END+1,15))|{END})-{0}):
    sc.frame_set(f)
    dg=bpy.context.evaluated_depsgraph_get()
    def evaluated(o):
        return o.evaluated_get(dg)
    seconds=(f-1)/FPS
    expected=levels(seconds)
    c=evaluated(sc.camera)
    xyz,at,mm=lens(seconds,expected[0])
    gap=(c.matrix_world.translation-Vector(xyz)).length
    max_gap=max(max_gap,gap)
    assert gap<.12 and abs(c.data.lens-mm)<.01,(f,gap,c.data.lens,mm)
    visible=frame(38.4)<=f<frame(50.65)
    assert bool(evaluated(back).hide_render)!=visible and bool(evaluated(back).hide_viewport)!=visible, f
    if f in target_frames or f%15==1:
        direction=c.matrix_world.to_quaternion()@Vector((0,0,-1))
        hit,loc,normal,index,obj,matrix=sc.ray_cast(dg,c.matrix_world.translation,direction,distance=1800)
        if hit:
            dist=(loc-c.matrix_world.translation).length
            minray=min(minray,dist)
            assert dist>5,(f,dist,obj.name)
    opening={k:abs(evaluated(o).rotation_euler.z)>.0001 for k,o in flags.items()}
    for k,v in opening.items():
        side=k.split('_')[0]
        first=TIMES[side+'_open'][0]
        final=TIMES[side+'_close'][1]
        assert (first<f<final)==v,(k,v,f)
        if v:assert abs(evaluated(level).location.z-(62.1 if side=='up' else 35))<.001
    if frame(35)<=f<=frame(55) or f in (1,END):
        for o in water:
            index=o['passage_water_index']
            if o['passage_section'] and not visible:continue
            ev=evaluated(o)
            # World elevation of the top of the water volume, with the separate
            # section base removed. Object bounds are evaluated after shape keys.
            h=max((ev.matrix_world@Vector(v)).z for v in ev.bound_box)
            if o['passage_section']:h-=1000.
            e=abs(h-expected[index])
            errors[o.name]=max(e,errors.get(o.name,0))
            assert e<.005,(f,o.name,h,expected[index],e)
        checks+=1
        if visible:
            height=evaluated(section).matrix_world.translation.z-1000.
            assert abs(height-expected[0])<.005,(f,height,expected[0])
    if f in [frame(t) for t in (35,40,45,50,55)]:
        hold.append([int(seconds),*[round(h,3) for h in expected]])
report={'passed':True,'sha256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),
        'max_balance_error_m3':check(),'geometry_frames':checks,'cut_count':len(SHOTS),
        'max_water_height_error_m':errors,'max_camera_position_error_m':max_gap,
        'minimum_camera_centre_ray_hit_m':minray,
        'water_m_by_time_s':hold,'section_frames':[frame(38.4),frame(50.65)-1],
        'notes':'主场景水位在降水全过程逐帧检查，剖段在可见帧检查。影片用估算工况和简化库容，几何误差为插值与计算的偏差，不代表工程精度。'}
out.parent.mkdir(exist_ok=True,parents=True)
out.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
print('PASSAGE WATER OK',checks,max_gap,max(errors.values()),minray)
