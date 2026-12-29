"""Reopen, verify cross-sectional levels / clearances, and optionally export a standalone PBR GLB."""
import bpy,sys,json,math,struct,hashlib
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parents[1]
qa=root/'references'/'核验'
if '--staging' in sys.argv:qa=qa/'调试'
dest=qa if '--staging' in sys.argv else root/'output'
(root/'references'/'核验').mkdir(parents=True,exist_ok=True)
if '--check-cycle' in sys.argv:
    qa=root/'_cycle';dest=qa
bpy.ops.wm.open_mainfile(filepath=str(dest/'Madao.blend'))
s=next(ss for ss in bpy.data.scenes if ss.name.startswith('01'))
cut=next(ss for ss in bpy.data.scenes if ss.name.startswith('02'))
expl=next(ss for ss in bpy.data.scenes if ss.name.startswith('03'))
bpy.context.window.scene=s
report={'sha256':hashlib.sha256((dest/'Madao.blend').read_bytes()).hexdigest(),'blender':bpy.app.version_string,'scenes':[q.name for q in bpy.data.scenes],'viewpoints':[q.name for base in (s,cut,expl) for q in base.objects if q.type=='CAMERA' and not q.get('passage_camera')],'mesh_checks':{},'units':'m'}
for passage in (q for q in bpy.data.scenes if q.name.startswith('04 ')):
    assert passage.camera and passage.camera.get('passage_camera')
    assert passage.frame_end==2700 and passage.render.fps==30
    report['passage']={'camera':passage.camera.name,'frames':passage.frame_end,
        'markers':len(passage.timeline_markers),'objects':len(passage.objects)}
for other in (q for q in bpy.data.scenes if q.name.startswith(('05 ','06 '))):
    assert other.camera and other.render.fps==30
    assert other.frame_end==(6750 if other.name.startswith('05 ') else 5400)
    report.setdefault('cycle',{})[other.name]=dict(camera=other.camera.name,frames=other.frame_end,objects=len(other.objects))
for sc in (s,cut,expl):
    mesh=[o for o in sc.objects if o.type=='MESH']
    assert sc.camera and len(mesh)>5
    report['mesh_checks'][sc.name]=dict(meshes=len(mesh),triangles_before_modifiers=sum(len(o.data.loop_triangles) for o in mesh))
    for o in mesh:
        if 'count' in o:
            assert len(o.data.vertices)==int(o['count']) and any(m.type=='NODES' and m.node_group for m in o.modifiers),o.name
            report['instances']=report.get('instances',0)+int(o['count'])
        else:assert o.data.vertices and o.data.polygons, o.name
        assert all(math.isfinite(v) for p in o.bound_box for v in p),o.name
        if o.data.validate(verbose=False):
            print('WARNING: geometry correction during validation',o.name)
            report.setdefault('geometry_corrections',[]).append(o.name)
def bbox(o):
    vv=[o.matrix_world@Vector(c) for c in o.bound_box]
    return [(round(min(v[i] for v in vv),3),round(max(v[i] for v in vv),3)) for i in range(3)]
def get(prefix):
    return [o for o in s.objects if o.name.startswith(prefix) and o.type=='MESH']
ch=sorted((bbox(o) for o in get('闸室 · ')),key=lambda b:b[1][0])
print('WATER CHECK',ch)
assert len(ch)==2 and all(abs(pair[1][1]-pair[1][0]-34)<.002 for pair in ch)
assert abs(ch[1][1][0]-ch[0][1][0]-74)<.002
report['chamber_surfaces']=ch
report['centreline_spacing']=74
report['mitre_leaves']=len(get('人字门叶'))
assert report['mitre_leaves']==8
report['water_elevations']={}
for i,h in [('Ⅰ',48.65),('Ⅱ',43.6),('Ⅲ',38.55)]:
    water=[bbox(o)[2] for o in get('省水池 '+i+' · ')]
    assert len(water)==2 and all(abs(ll[0]-h)<.002 for ll in water),(i,water)
    report['water_elevations'][i]=water
def components(o):
    '''Connected solids in the saved mesh before bevels, in world coordinates.'''
    m=o.data
    neighbours=[[] for _ in m.vertices]
    for edge in m.edges:
        a,b=edge.vertices
        neighbours[a].append(b)
        neighbours[b].append(a)
    seen=set()
    matrix=o.matrix_world
    for i in range(len(neighbours)):
        if i in seen:continue
        seen.add(i)
        todo=[i]
        points=[]
        while todo:
            j=todo.pop()
            points.append(matrix@m.vertices[j].co)
            for k in neighbours[j]:
                if k not in seen:
                    seen.add(k)
                    todo.append(k)
        yield points

def dimensions(points):
    return tuple(max(v[i] for v in points)-min(v[i] for v in points) for i in range(3))

def check_columns():
    # The published total covers the whole facility. The allocation among
    # pools and stations is illustrative. Exclude walkways and stair supports.
    underground=set()
    counts={name:{'lower':0,'rectangular':0,'station':0} for name in ('左岸','右岸')}
    for prefix,key in [('Ⅲ · 地下池圆柱','lower'),('池内 · 矩形墩列','rectangular'),
                       ('圆柱支承 · 柱帽','station')]:
        meshes=get(prefix)
        assert len(meshes)==2,(prefix,len(meshes))
        for o in meshes:
            for pts in components(o):
                a,b,h=dimensions(pts)
                x,y=(round(sum(v[i] for v in pts)/len(pts),4) for i in (0,1))
                if key=='lower':
                    assert abs(h-8.3)<.001 and abs(min(v.z for v in pts)-38.55)<.001,o.name
                    shaft=[v for v in pts if 38.56<v.z<46.84]
                    assert shaft and max(abs(math.hypot(v.x-x,v.y-y)-.75) for v in shaft)<.001,o.name
                    assert (x,y) not in underground,(x,y)
                    underground.add((x,y))
                elif key=='rectangular':
                    if not (h>6 and max(a,b)<2.5):continue  # omit the long wall ribs
                elif not (h>15 and max(a,b)<2.5 and abs(min(v.z for v in pts)-48.65)<.001):
                    continue   # disallow shorter collars, landings and stair legs
                counts['左岸' if y>0 else '右岸'][key]+=1
    assert all(list(bank.values())==[553,66,32] for bank in counts.values()),counts
    assert len({p[0] for p in underground})==79 and len({p[1] for p in underground})==14
    total=sum(sum(q.values()) for q in counts.values())
    assert total==1302,total
    # The short positive-bank slice reuses the same column centres.
    positions=[]
    for o in cut.objects:
        if o.name.startswith('剖段 / Ⅲ · 地下池圆柱'):
            for pts in components(o):
                positions.append(tuple(round(sum(v[i] for v in pts)/len(pts),4) for i in (0,1)))
    assert len(positions)==63 and set(positions)=={(x,y) for x,y in underground if abs(x)<17 and y>0}
    report['pool_columns']={'total':total,'estimated_allocation':counts,
                            'section_columns':len(positions),'shaft_diameter_m':1.5,'height_m':8.3}

def check_upstream_frames():
    frames={}
    for o in get('加劲肋与背拉杆'):
        if bbox(o)[0][1]>=0:continue
        beams=[]
        webs=[]
        diagonals=[0,0]
        for pts in components(o):
            dx,dy,dz=dimensions(pts)
            if dy>15 and dz<.5:
                beams.append(sum(q.z for q in pts)/len(pts))
            elif dz>15 and dx>1 and dy<2:
                # One full-depth web at the start of each bay. The meeting
                # post on the opposite end belongs to the main leaf mesh.
                webs.append(round(sum(q.y for q in pts)/len(pts),3))
            elif dy>10 and dz>10:
                dy_signed=max(pts,key=lambda q:q.z).y-min(pts,key=lambda q:q.z).y
                diagonals[int(dy_signed>0)]+=1
        beams.sort()
        heights=beams[::2]
        assert len(beams)==26 and all(b-a<.001 for a,b in zip(heights,beams[1::2])),o.name
        assert all(b-a>.5 for a,b in zip(heights,heights[1:])),o.name
        assert heights[3]-heights[0] < heights[-1]-heights[-4],o.name
        assert len(webs)==len(set(webs))==8 and diagonals==[3,3],(o.name,webs,diagonals)
        frames[o.name]={'bays':len(webs),'rows':len(heights)-1,'rods':sum(diagonals)}
    assert len(frames)==4,frames
    report['upstream_gate_frames']=frames

check_columns()
check_upstream_frames()
images=[im.filepath for im in bpy.data.images if im.source=='FILE' and im.users and not im.packed_file and im.filepath]
report['unpacked_model_images']=images
assert not images
scans={im.name:im.packed_file.size for im in bpy.data.images if im.source=='FILE' and im.users and im.packed_file}
report['packed_textures']=scans
sys.dont_write_bytecode=True
sys.path.insert(0,str(root/'src'))
import canal_water as water
report['water']=water.validate(s)
assert len(scans)==9 and set(report['water']['packed_fields'])<=scans.keys() and all(n>0 for n in scans.values()),scans
expected=set('ABCDEFGHIJKLMNOPQRSTUVWXYZ')|{'W2','W3','X3','D4','Y2','Y3','V2','X2','O2','O3','O4','D2','B2','D3'}
assert len(report['viewpoints'])==len(expected) and {n.split()[0] for n in report['viewpoints']}==expected,report['viewpoints']
if '--local-gpu' in sys.argv:
    assert all(sc.cycles.device=='GPU' for sc in bpy.data.scenes if sc.render.engine=='CYCLES')
assert s.unit_settings.scale_length==1
assert not report.get('geometry_corrections')
print(json.dumps(report,ensure_ascii=False))
(qa/'checks.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
if '--glb' in sys.argv:
    # Work on the in-memory copy only. Keep Blender file node graphs intact.
    bpy.ops.object.select_all(action='DESELECT')
    # A lightweight stand-in per crown keeps the distant valley in portable viewers.
    for ob in list(s.objects):
        if ob.type in ['MESH','EMPTY'] and 'count' not in ob:ob.select_set(True)
        if 'count' not in ob:continue
        if ob.name.startswith('近岸坡草'):continue  # detailed blades stay in the native scene
        pts=ob.data
        vv=[];ff=[]
        for pt,scale,yaw in zip(pts.vertices,pts.attributes['size'].data,pts.attributes['yaw'].data):
            x,y,z=pt.co
            r=scale.value
            if (abs(x)>1900 or abs(y)>980) and '廊桥' not in ob.name: continue
            j=len(vv);vv.extend([(x,y,z-.56*r),(x+.5*r,y, z+8.72*r)])
            for i in range(5):
                a=yaw.value+i*math.tau/5
                k=j+2+i;l=j+2+(i+1)%5
                vv.append((x+3.74*r*math.cos(a),y+3.54*r*math.sin(a),z+(4.9+.62*math.cos(a*3))*r))
                ff.extend([(j,l,k),(k,l,j+1)])
        me=bpy.data.meshes.new('低模林带')
        me.from_pydata(vv,[],ff);me.materials.append(bpy.data.materials['叶簇 · 0'+str(2+len(bpy.data.meshes)%5)])
        me.polygons.foreach_set('use_smooth',[True]*len(ff));me.update()
        obj=bpy.data.objects.new('低模林带 '+ob.name,me);s.collection.objects.link(obj);obj.select_set(True)
    for m in bpy.data.materials:
        if not m.use_nodes:continue
        tree=m.node_tree
        bs=next((n for n in tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
        if bs:
            bs.inputs['Base Color'].default_value=m.diffuse_color
            for key in ('Normal','Base Color','Roughness','Coat Normal','Metallic'):
                for link in list(bs.inputs[key].links):tree.links.remove(link)
    water_names=water.portable_water(s)
    glb=dest/'Madao.glb'
    bpy.ops.export_scene.gltf(filepath=str(glb),export_format='GLB',use_selection=True,export_apply=False,export_texcoords=True,export_materials='EXPORT',export_cameras=False,export_lights=False,export_yup=True,export_animations=False)
    with glb.open('rb') as f:
        magic,version,total,ln,t=struct.unpack('<4s4I',f.read(20))
        assert magic==b'glTF' and version==2 and total==glb.stat().st_size and t==0x4e4f534a
        j=json.loads(f.read(ln))
        assert len(j['meshes'])>=90
        assert not any('uri' in b for b in j.get('buffers',[])+j.get('images',[]))
        assert not any('剖段' in n.get('name','') or '分解图' in n.get('name','') for n in j.get('nodes',[]))
        assert any('库区及丘陵' in n.get('name','') for n in j.get('nodes',[]))
        portable={m['name']:m for m in j['materials'] if m.get('name') in water_names}
        assert set(portable)==water_names,(set(portable),water_names)
        assert all(m.get('normalTexture') for m in portable.values()),portable
        assert all('bufferView' in im for im in j['images'])
        for mesh in j['meshes']:
            for p in mesh['primitives']:
                if 'material' in p and j['materials'][p['material']].get('name') in water_names:
                    assert 'TEXCOORD_0' in p['attributes'],mesh['name']
        print('GLB bytes, meshes, materials:',total,len(j['meshes']),len(j['materials']))
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(glb))
    reloaded=[o for o in bpy.context.scene.objects if o.type=='MESH']
    assert len(reloaded)>=90
    assert all(any(n.type=='NORMAL_MAP' and n.inputs['Color'].is_linked for n in bpy.data.materials[name].node_tree.nodes) for name in water_names)
    print('GLB re-imported meshes:',len(reloaded))
    report['glb']={'water_normals':sorted(portable),'embedded_images':len(j['images']),'sha256':hashlib.sha256(glb.read_bytes()).hexdigest(),'bytes':total,'reimported':len(reloaded),'meshes':len(j['meshes']),'materials':len(j['materials']),'source_blend':(dest/'Madao.blend').stat().st_size}
    (qa/'checks.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
