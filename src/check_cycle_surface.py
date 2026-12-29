"""Reopen the staged .blend and verify the visible moving geometry in scene 06.
Run with blender -b FILE --disable-autoexec --python-exit-code 1 -P src/check_cycle_surface.py -- report.json
"""
from pathlib import Path
import bpy,sys,hashlib,json
import numpy as np
from mathutils import Vector
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
import check_passage_clearance as geo
import cycle_state
from cycle_surface import END,JOIN,FPS,SHOTS_ALL,frame,CUTS,camera_pose,wake,GATES


def verify(sc,report):
    def tag(k):
        o,=[o for o in sc.objects if o.get(k)]
        return o
    def evaluated(o):return o.evaluated_get(dg)
    def visible(o,on,f):
        e=evaluated(o)
        assert bool(e.hide_render)!=on and bool(e.hide_viewport)!=on,(f,o.name,on,e.hide_render,e.hide_viewport)
    def top(o):
        e=evaluated(o)
        return max((e.matrix_world@Vector(v)).z for v in e.bound_box)
    def gap(a,b):
        return float(np.linalg.norm(np.maximum(0.,np.maximum(b[0]-a[1],a[0]-b[1]))))
    def limit(k,v,tol=.001):
        report['max_error'][k]=max(report['max_error'].get(k,0.),float(abs(v)))
        assert abs(v)<tol,(f,k,v,tol)
    assert (sc.frame_start,sc.frame_end,sc.render.fps)==(1,END,30)
    assert all(sc.timeline_markers.get(title).frame==frame(t) for t,title in SHOTS_ALL)
    source=next(s for s in bpy.data.scenes if s.name.startswith('04 '))
    assert not set(sc.objects)&set(source.objects)
    assert not any(m.name.startswith(('双向 /','上行船 |')) for o in source.objects for m in (s.material for s in o.material_slots) if m)
    assert source.frame_end==2700
    bpy.context.window.scene=sc
    sc.frame_set(1)
    dg=bpy.context.evaluated_depsgraph_get()
    ships=[tag('cycle_down_ship'),tag('cycle_up_ship')]
    sides=[tag('cycle_down_section'),tag('cycle_up_section')]
    wings={o['passage_leaf']:o for o in sc.objects if 'passage_leaf' in o}
    rams=[o for o in sc.objects if 'passage_ram' in o]
    assert len(wings)==4 and len(rams)==8
    water=[o for o in sc.objects if 'passage_water_index' in o]
    assert len(water)==7
    station=tag('passage_level')
    basin=tag('passage_chamber')
    wells=tag('passage_pockets')
    carts=tag('passage_bollards')
    back=tag('cycle_back')
    raft=tag('cycle_wake')
    assert any(m.material.name.startswith('上行船 |') for part in ships[1].children for m in part.material_slots)
    assert all(c.target.name in sc.objects for o in rams for c in o.constraints)
    for o in sc.objects:
        for slot in o.material_slots:
            if slot.material is None: continue
            m=slot.material
            assert not m.name.startswith(('通航 / ','通航演示 · ')),(o.name,m.name)
            if m.name.startswith('双向 / '):
                node=next(n for n in m.node_tree.nodes if n.type=='GROUP')
                assert any(n.type=='TEX_COORD' and n.object==raft for n in node.node_tree.nodes)
    # Use local hull vertices, not the untransformed mesh AABB, for rotating leaves.
    rigid={}
    skip={*ships,*rams,basin,wells,carts}
    for obj in [*ships,*wings.values()]:
        if obj==ships[1]:sc.frame_set(JOIN)
        inv=evaluated(obj).matrix_world.inverted()
        parts=[p for p in obj.children_recursive if p.type=='MESH' and p not in rams]
        skip.update(parts)
        vertices=np.vstack([geo.coordinates(x,inv@x.matrix_world) for x in (evaluated(o) for o in parts)])
        rigid[obj]=geo.hull_prism(vertices)
    for o in rams:rigid[o]=np.asarray(evaluated(o).bound_box)
    bbox=np.empty((END,2,3))
    last=None
    rayframes={frame(t) for t,_ in SHOTS_ALL}|{END}
    near=1e6
    for f in range(1,END+1):
        sc.frame_set(f)
        t=(f-1)/FPS
        h=cycle_state.levels(t)
        leg=int(f>=JOIN)
        sign=1-2*leg
        ship=ships[leg]
        mat=evaluated(ship).matrix_world
        limit('heading',mat[0][1]-sign)
        limit('station_x_m',mat.translation.x-cycle_state.vessel(t))
        limit('axis_y_m',mat.translation.y-37.)
        limit('ship_z_m',mat.translation.z-h[0])
        if last is not None and f!=JOIN: assert sign*(mat.translation.x-last)>=-.0001,(f,mat.translation.x,last)
        last=mat.translation.x
        section=any(frame(a)<=f<frame(b) for a,b in CUTS)
        visible(back,section,f)
        if section:
            side=evaluated(sides[leg]).matrix_world
            limit('section_ship_m',side.translation.z-1000.-h[0])
            limit('section_heading',side[0][1]-sign)
        for j in (0,1):
            visible(ships[j],j==leg,f)
            visible(sides[j],section and j==leg,f)
            if f in rayframes:
                for o in ships[j].children:visible(o,j==leg,f)
                for o in sides[j].children:visible(o,section and j==leg,f)
        z=evaluated(station).matrix_world.translation.z
        limit('level_m',z-h[0])
        limit('chamber_m',top(basin)-z)
        limit('bollards_m',top(carts)-3.02-z)
        limit('wells_m',top(wells)-z)
        for o in water:
            if o['passage_section'] and not section:continue
            limit('water_geometry_m',top(o)-1000.*o['passage_section']-h[o['passage_water_index']])
        wake_mat=evaluated(raft).matrix_world
        limit('wake_heading',wake_mat[0][0]-sign)
        limit('wake_amplitude',wake_mat.translation.z-wake(t))
        limit('wake_position_m',wake_mat.translation.x-mat.translation.x)
        b=bbox[f-1]=geo.bounds(rigid[ship],mat)
        for key,o in wings.items():
            head=0 if key.startswith('up_') else 1
            magn=abs(o.animation_data.action.fcurves[0].keyframe_points[1].co.y)
            openness=abs(evaluated(o).rotation_euler.z)/magn
            limit('openness',openness-cycle_state.gates(t)[head])
            if openness>1e-4: limit('head_m',h[0]-(62.1 if head==0 else 35.))
        for o in [*wings.values(),*rams]:
            dist=gap(b,geo.bounds(rigid[o],evaluated(o).matrix_world))
            assert dist>.0001,(f,o.name,dist)
            d=report['gate_gaps_m'][leg]
            key=o.name
            if key not in d or dist<d[key]['m']: d[key]={'frame':f,'m':dist}
        camera=evaluated(sc.camera)
        xyz,at,mm=camera_pose(t,h[0])
        limit('camera_m',(camera.matrix_world.translation-Vector(xyz)).length,.12)
        limit('lens_mm',camera.data.lens-mm,.01)
        if f in rayframes:
            direction=camera.matrix_world.to_quaternion()@Vector((0,0,-1))
            hit,loc,_,_,obj,_=sc.ray_cast(dg,camera.matrix_world.translation,direction,distance=1700)
            if hit:
                dist=(loc-camera.matrix_world.translation).length
                near=min(near,dist)
                assert dist>5.,(f,obj.name,dist)
        if not (f%900):print('06',f,'camera',round(near,2),'m',flush=True)
    report.update(frames_checked=END,shots=len(SHOTS_ALL),min_camera_hit_m=near)
    y=geo.coordinates(carts,evaluated(carts).matrix_world)[:,1]
    margin=min(y[y>37].min()-bbox[:,1,1].max(),bbox[:,0,1].min()-y[y<37].max())
    assert margin>0
    report['bollard_side_margin_m']=round(float(margin),4)
    zones={}
    for name,mask in [('up',[(0,35),(145,180)]),('drop',[(35,55),(125,145)]),('down',[(55,125)])]:
        parts=np.vstack([bbox[frame(a)-1:frame(b)] for a,b in mask])
        zones[name]=parts[:,0].min(0),parts[:,1].max(0)
    sc.frame_set(1)
    skip.update(o for o in sc.objects if 'passage_slot_water' in o or 'passage_water_index' in o or o.name.startswith(geo.WATER))
    geo.static(sc,skip,zones,report)
    assert not report['failures'],report['failures']


if __name__=='__main__':
    out=Path(sys.argv[sys.argv.index('--')+1]).resolve()
    sc=next(s for s in bpy.data.scenes if s.name.startswith('06 '))
    report=dict(scene=sc.name,sha256=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),
                method='逐帧核验船体、艏向、船闸、闸室水面、浮筒、可见剖面和镜头。静态结构按高、低和换水区间计算包络。仅用于检查动画。',
                passed=False,max_error={},gate_gaps_m=[{},{}],failures=[])
    try:
        verify(sc,report)
        report['passed']=True
        print('CYCLE SURFACE VERIFIED',report['max_error'],flush=True)
    except Exception as e:
        report['failures'].append(repr(e))
        raise
    finally:
        out.parent.mkdir(parents=True,exist_ok=True)
        out.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
