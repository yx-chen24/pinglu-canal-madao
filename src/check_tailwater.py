"""Probe the saved model, independently of the generation code.
Check surface continuity along five narrow routes in the downstream confluence.
These checks describe the rendered geometry only.
"""
import bpy,json,sys,math
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
root=Path(__file__).resolve().parents[1]
qa=root/'references'/'核验'
stage='--staging' in sys.argv
if stage:qa=qa/'调试'
bpy.ops.wm.open_mainfile(filepath=str((qa if stage else root/'output')/'Madao.blend'),
                          load_ui=False,use_scripts=False)
scene=next(s for s in bpy.data.scenes if s.name.startswith('01'))
bpy.context.window.scene=scene
graph=bpy.context.evaluated_depsgraph_get()
cache=[]
for o in scene.objects:
    if o.type!='MESH' or o.hide_render or 'count' in o:continue
    box=[o.matrix_world @ Vector(corner) for corner in o.bound_box]
    if any(max(q[idx] for q in box)<a or min(q[idx] for q in box)>b
           for idx,(a,b) in enumerate(((190,700),(-135,260),(33,82)))):continue
    ob=o.evaluated_get(graph)
    mesh=ob.to_mesh()
    try:
        vertices=[ob.matrix_world @ v.co for v in mesh.vertices]
        bv=BVHTree.FromPolygons(vertices,[tuple(f.vertices) for f in mesh.polygons])
        cache.append((o.name,bv))
    finally:
        ob.to_mesh_clear()
def ray(point,dir,dist):
    hits=[]
    for key,t in cache:
        xyz,normal,idx,d=t.ray_cast(Vector(point),Vector(dir),dist)
        if xyz is not None:hits.append((d,key,xyz))
    assert hits,point
    return min(hits,key=lambda t:t[0])
paths={
 '右岸主导航墙背后水带':[(217,-72),(260,-78),(320,-84),(371,-91),(416,-92)],
 '导航墙与岛之间':[(222,79),(295,87),(360,97),(397,97),(445,113)],
 '分隔岛与跌水侧墙之间':[(260,161),(370,161),(434,148),(445,113)],
 '跌水下游':[(303,190.5),(375,190.5),(430,157),(445,113)],
 '靠山侧回水区':[(273,216),(378,218),(431,176),(445,113)]}
result={'scope':'Saved model only. Vertical rays sample exposed surfaces. Trees are omitted. No hydraulic or as-built validation.',
        'model':'Madao.blend','paths':{},'structures':[]}
for label,poly in paths.items():
    count=0
    for (x,y),(u,v) in zip(poly,poly[1:]):
        n=math.ceil(math.hypot(u-x,v-y))
        for j in range(n+1):
            xx=x+(u-x)*j/n;yy=y+(v-y)*j/n
            _,ob,h=ray((xx,yy,77),(0,0,-1),50.)
            assert '下游引航道' in ob and abs(h[2]-35.)<.001,(label,xx,yy,ob,h)
            count+=1
    result['paths'][label]=dict(stations=poly,samples=count,height=35.)
for x,y,lo,hi in [(241,190.5,52.19,52.21),(285.5,190.5,52.55,52.63),
                  (293,190.5,46,49),(342,173,41,41.3),(342,208,41,41.3),
                  (292,122,39.99,40.01),(420,117,35.3,36.1),
                  (387,173,34.99,35.01),(387,208,34.99,35.01)]:
    _,name,h=ray((x,y,77),(0,0,-1),50.)
    assert lo<=h[2]<=hi,(x,y,name,h)
    result['structures'].append(dict(x=x,y=y,top=round(h.z,4),object=name))
cam=next(o for o in scene.objects if o.name.startswith('W ') and o.type=='CAMERA')
scene.render.resolution_x=1080;scene.render.resolution_y=1440
result['W']=[]
# First-hit tests for the road, apron, both walls and exposed weir in the photo view.
# Road rays include three points on asphalt in the supplied W image at
# (120,1398), (550,1300), (1000,1174). They don't depend on the generator.
for pt,prefix in [((592,189,53.2),'临水公路'),((575.341,211.887,52.4),'临水公路 · 路面与支挡'),
                ((595.111,189.124,52.4),'临水公路 · 路面与支挡'),((606.219,173.798,52.4),'临水公路 · 路面与支挡'),
                ((421,117,35.32),'分隔岛'),((372.8,173,38),'跌水'),
                ((372.8,208,38),'跌水'),((293.,189,46.50),'跌水')]:
    d=Vector(pt)-cam.location
    _,name,hit=ray(cam.location,d.normalized(),d.length+3.)
    print('W',pt,name,list(hit))
    assert name.startswith(prefix),(pt,hit,name)
    projected=world_to_camera_view(scene,cam,hit)
    result['W'].append({'hit':name,'location':[round(q,3) for q in hit],
                        'uv':[round(projected.x*1080,2),round((1-projected.y)*1440,2)]})
result['passed']=True
print('PASS',sum(q['samples'] for q in result['paths'].values()))
(qa/'tailwater.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')

