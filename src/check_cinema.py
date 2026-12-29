"""Run with Blender in background on staging or on the delivered native file."""
import bpy,sys,json,hashlib,runpy
import numpy as np
from pathlib import Path
from mathutils import Vector
sys.dont_write_bytecode=True
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root/'src'))
from cycle_state import levels
args=sys.argv[sys.argv.index('--')+1:]
folder=root/'_cine'; folder.mkdir(exist_ok=True)
def sha(data):return hashlib.sha256(data).hexdigest()
def openproject(name):
    bpy.ops.wm.open_mainfile(filepath=str((root/name).resolve()),use_scripts=False,load_ui=True)
def fingerprint():
    screen=bpy.context.window.screen
    result={'views':[(a.spaces.active.camera.name if a.spaces.active.camera else None,
             a.spaces.active.region_3d.view_perspective,a.spaces.active.shading.type) for a in screen.areas if a.type=='VIEW_3D']}
    for sc in bpy.data.scenes:
        if sc.name.startswith('06 '):continue
        objects=[]
        for o in sc.objects:
            row=[o.name,o.type,o.hide_render,o.hide_viewport,tuple(o.matrix_world.translation)]
            if o.type=='MESH':
                row.extend((len(o.data.polygons),len(o.data.vertices),[s.material.name if s.material else None for s in o.material_slots]))
            if o.type=='LIGHT':row.extend([o.data.energy,tuple(o.data.color)])
            objects.append(row)
        result[sc.name]=[sc.camera.name,sc.frame_start,sc.frame_end,len(objects),sha(json.dumps(sorted(objects)).encode())]
    return result
if len(args)>1:
    openproject(args[1]);orig=fingerprint()
openproject(args[0]);current=fingerprint()
summary=dict(file=sha(Path(bpy.data.filepath).read_bytes()),scene_checks=current)
if len(args)>1:
    print('Changed',[(k,orig[k],current[k]) for k in orig if current[k]!=orig[k]],flush=True)
    assert orig==current
    summary['preserved_01_05']=True
assert len(bpy.data.scenes)==6 and bpy.context.window.scene.name.startswith('01 ')
sc=next(s for s in bpy.data.scenes if s.name.startswith('06 '))
summary['photo']=info=json.loads(sc['片场参数'])
assert sum(info['green'].values())==32319 and info['practical']['masts']>0 and info['walls']['slots']>0
info['packed_images']=len([i for i in bpy.data.images if i.users and i.source=='FILE' and i.packed_file])
assert info['packed_images']==9
ops=bpy.data.collections['06 运维现场']
info['operations']=len(ops.all_objects)
info['ops_polygons']=sum(len(o.data.polygons) for o in ops.all_objects)
assert info['operations']==20 and info['ops_polygons']>=37840
assert not any('_cine' in p for p in bpy.utils.blend_paths(absolute=False,packed=True))
assert sc.render.fps==30 and sc.frame_start==1 and sc.frame_end==5400
assert sc.render.engine=='CYCLES' and sc.cycles.device=='GPU'
bpy.context.window.scene=sc
assert sc.camera.get('分镜主相机')
assert len([c for c in sc.objects if c.get('特写')])==4
assert sc.use_audio and not sc.render.use_sequencer
st=sc.sequence_editor.strips[0]
assert not st.mute and st.frame_final_duration==5400 and st.frame_start==1 and st.sound.packed_file
summary['sound']=sha(st.sound.packed_file.data)
assert summary['sound']==sha((root/'audio/Madao-ambience.wav').read_bytes())
print('PACKED',summary,flush=True)
bpy.ops.sound.mixdown(filepath=str(folder/'blender-mix.wav'),container='WAV',codec='PCM',format='S16',split_channels=False)
# Confirm decoded frames in Blender itself. The audio backend may append a
# silent block of padding after the exact 180-second sequence.
import wave
def pcm(file):
    with wave.open(str(file),'rb') as w:
        assert w.getnchannels()==2 and w.getframerate()==48000 and w.getsampwidth()==2
        return np.frombuffer(w.readframes(w.getnframes()),'<i2')
src=pcm(root/'audio/Madao-ambience.wav')
mixed=pcm(folder/'blender-mix.wav')
assert len(src)==2*8640000 and np.array_equal(src,mixed[:len(src)])
summary['mixdown_samples_matched_per_channel']=len(src)//2
summary['padding_samples_per_channel']=(len(mixed)-len(src))//2
info['sun']={}
for f in (83,220,1400,2300,3140,3800,4530,4866,5350):
    sc.frame_set(f)
    dg=bpy.context.evaluated_depsgraph_get()
    sun=next(o for o in sc.objects if o.type=='LIGHT' and o.data.type=='SUN').evaluated_get(dg)
    info['sun'][f]=round(sun.data.energy,3)
assert info['sun'][4866]<.5 and info['sun'][1400]>4
g=next(g for g in bpy.data.node_groups if '模板拼缝' in g.name)
v=g.animation_data.action.fcurves[0]
info['wall_error_m']=max(abs(v.evaluate(f)-levels((f-1)/30)[0]) for f in range(1,5401))
assert info['wall_error_m']<.005
print('CINE levels',info['wall_error_m'],flush=True)
# Check every clump using its actual prototype radius and original ground faces.
import cine_banks as bank
reservation=bank._exclude(sc)
terrain=[]
for name in bank.TERRAIN:
    o=next(o for o in sc.objects if o.name.startswith(name))
    co,tri=bank._triangles(o)
    terrain.append(bank.BVHTree.FromPolygons(co.tolist(),tri.tolist(),all_triangles=True))
planting=bpy.data.collections[bank.GROUP]
info['planting_checks']={}
for item in planting.objects:
    proto=next(j for j in planting.children[0].objects if j.name.startswith(item['种类']))
    co,tri=bank._triangles(proto)
    scales=item.data.attributes['株幅'].data
    upright=item['种类'] not in ('阴坡低灌','向阳草灌','芒草与枯穗')
    radius=max(np.linalg.norm(co[:,:2] if upright else co,axis=1))
    closest,misses,blocked=1e3,0,0
    for i,vtx in enumerate(item.data.vertices):
        x,y,z=vtx.co
        distance=reservation.find_nearest((x,y,0.),32.)[3]
        if distance is not None:
            clearance=distance-radius*scales[i].value
            closest=min(closest,clearance)
            blocked+=int(clearance<0)
        misses+=not any(g.find_nearest(vtx.co,.005)[0] is not None for g in terrain)
    info['planting_checks'][item['种类']]=dict(count=len(item.data.vertices),
            min_clearance_m=round(closest,3),ground_misses=misses,projected_overlaps=blocked)
    assert not misses and not blocked
# Gate impeller noise decays within 48 frames. Water exchange follows the
# eight fill/drain stages without a change of direction at the edit.
from cycle_surface import GATES
from cycle_state import EVENTS
from passage_timing import frame
control=next(o for o in sc.objects if o.name.startswith('水面扰动 · '))
for fc in control.animation_data.action.fcurves:
    if fc.array_index<2:
        ranges=[pair for x,y,z,w in GATES[('up','down')[fc.array_index]] for pair in ((x,y),(z,w))]
        extra=48
    else:
        ranges=[(frame(t),frame(t+5)) for t,_ in EVENTS];extra=0
    for f in range(1,5401):
        v=fc.evaluate(f)
        assert -.0001<=v<=1.0001
        assert (v>1e-5)==any(x<f<y+extra for x,y in ranges),(fc.array_index,f,v)
info['surface_disturbance_frames']=5400
ui=runpy.run_path(str(root/'src/views.py'))
for f,name in [(113,''),(890,'测量组'),(950,'巡检车'),(1634,'消落带'),(2300,''),(4866,'')]:
    ui['go'](bpy.context,'06',f,True,name)
    assert sc.frame_current==f and sc.camera.get('特写','')==name and bpy.context.window.scene==sc
summary['launcher_frames']=[113,890,950,1634,2300,4866]
summary['passed']=True
(folder/'cine_verified.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding='utf8')
print('CINEMA OK',flush=True)
