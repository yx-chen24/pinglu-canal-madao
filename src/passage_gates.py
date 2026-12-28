"""Kinematics for the downstream passage on lane I of the Madao study.

Build on an independent in-memory copy of the main scene. The presentation
model is a view of *closed* gates. Its walls have no mitre recesses. For the
moving version give the hidden heel of each leaf room to park in a recess,
without changing the mitre, sill, chamber width, lock axis or lane II.
Recesses, concealed pivots and operating gear are visual approximations.
No handlers, expressions or automatic script execution are needed on opening.
"""
import math
import bpy
from mathutils import Vector, Matrix
from form import Batch

CY = 37.0
WALL = 17.0              # centre line to vertical chamber side
ORIGINAL_HEEL = 17.35
SLOPE = 7.5 / ORIGINAL_HEEL
ANGLE = math.atan2(ORIGINAL_HEEL, 7.5)
HEEL = 19.18             # leaves park behind the wall face
SOCKET = 20.94
JAMB = 17.64
BEGIN, END, STAFF_END = -22.04, 2.82, 13.1
LABELS = {'up':'上闸首', 'down':'下闸首'}
# The arms, seat cladding, gauge and light were a single mesh with the deck.
MOVING = ('人字门叶 · ', '加劲肋与背拉杆 · ', '门叶节点与装配板 · ',
          '销轴与高强螺栓 · ', '检修走道桁架 · ', '角隅补板与翼缘 · ',
          '斜拉杆压板与接头 · ', '检修桥面、栏杆与托架 · ', '迎水面扶梯与面板分缝 · ')


def _first(items, label):
    items = list(items)
    if len(items) != 1:
        raise ValueError((label, [o.name for o in items]))
    return items[0]


def _parts(o):
    """Disjoint solids added by form.Batch, in their original vertex order."""
    vs = o.data.vertices
    edges = [[] for _ in vs]
    for edge in o.data.edges:
        a,b = edge.vertices
        edges[a].append(b)
        edges[b].append(a)
    faces = [[] for _ in vs]
    for p in o.data.polygons:
        faces[p.vertices[0]].append(p)
    seen = set()
    for i in range(len(vs)):
        if i in seen:
            continue
        order=[i]
        seen.add(i)
        for j in order:
            for q in edges[j]:
                if q not in seen:
                    order.append(q)
                    seen.add(q)
        order.sort()
        index = {j:k for k,j in enumerate(order)}
        pts = [vs[j].co.copy() for j in order]
        polys = [p for j in order for p in faces[j]]
        assert polys and all(p.material_index == polys[0].material_index for p in polys),o.name
        yield o.data.materials[polys[0].material_index], pts, [
            tuple(index[j] for j in p.vertices) for p in polys]


def _adopt(o):
    # Scene copies can have shared mesh data. Object copies are required.
    if o.data.users > 1:
        o.data=o.data.copy()
    assert o.parent is None and o.matrix_world == Matrix.Identity(4),o.name
    return o


def _mesh(group, label, batch, replacement=None):
    mesh=bpy.data.meshes.new(label)
    mesh.from_pydata(batch.v,[],batch.f)
    for mat in batch.ms:
        mesh.materials.append(mat)
    mesh.polygons.foreach_set('material_index',batch.ids)
    mesh.update()
    if replacement is None:
        o=bpy.data.objects.new(label,mesh)
        group.objects.link(o)
    else:
        o=replacement
        old=o.data
        o.data=mesh
        if old.users==0:
            bpy.data.meshes.remove(old)
    return o


def _empty(group,label,location):
    o=bpy.data.objects.new(label,None)
    group.objects.link(o)
    o.empty_display_type='PLAIN_AXES'
    o.empty_display_size=.62
    o.location=location
    return o


def _bounds(vs):
    return [tuple((min(s),max(s))) for s in zip(*vs)]


def _trim_piers(scene, head, base, sill):
    """Cut profiles directly into the finite solids, without live Booleans."""
    left=base+BEGIN
    right=base+END
    limit=base+STAFF_END
    for prefix in ('闸首中墩与边墩','闸首 · 深灰铺装','护角与墩面'):
        obj=_first((o for o in scene.objects if o.name.startswith(prefix)
            and any(c.name.startswith(LABELS[head]+' ') for c in o.users_collection)),prefix)
        _adopt(obj)
        batch=Batch()
        for mat,vs,faces in _parts(obj):
            (xa,xb),(ya,yb),(za,zb)=_bounds(vs)
            if prefix=='护角与墩面':
                # A joint strip on the wall follows its new back face.
                if ya>0:
                    t=1 if ya>CY else -1
                    r=(SOCKET if xa<right else JAMB) if left<xa<limit else WALL
                    for v in vs:
                        v.y=CY+t*(r+v.y-ya)
                batch.add(mat,vs,faces)
                continue
            # Only the two solids opening onto the first lane.
            t=1 if 53.95<ya<54.8 else (-1 if 19.19<yb<20.05 else 0)
            if not t or zb<30:
                batch.add(mat,vs,faces)
                continue
            assert len(vs)==8 and xa<left<right<limit<xb,(obj.name,xa,xb,ya,yb)
            y0,y1=(ya,yb) if t==1 else (yb,ya)
            if za<sill:
                batch.block(mat,xa,xb,ya,yb,za,sill)
                za=sill
            # One concave extrusion avoids artificial joints in the concrete.
            ycut=CY+t*SOCKET
            ygauge=(CY+t*JAMB if prefix=='闸首中墩与边墩' else y0)
            boundary=[(xa,y0),(left,y0),(left,ycut),(right,ycut),(right,ygauge)]
            if ygauge!=y0:
                boundary.extend([(limit,ygauge),(limit,y0)])
            boundary.extend([(xb,y0),(xb,y1),(xa,y1)])
            batch.xy(mat,boundary,za,zb)
        _mesh(None,obj.name,batch,obj)

    # The footings of the static model spanned the new recess. Tuck only the
    # affected two bases of the overhead gantry behind the recess. Keep their
    # bearings and cap beams in their original positions.
    tower=_first((o for o in scene.objects if o.name.startswith(
        LABELS[head]+' · 桁架端塔、固定墩柱与支座')),head+' gantry')
    _adopt(tower)
    for v in tower.data.vertices:
        x,y,z=v.co
        if left<x<right and z<79 and ((13<y<17) or (56<y<60)):
            t=1 if y>CY else -1
            centre=58 if t==1 else 15
            new=59.45 if t==1 else 14.55
            # Roll the column centre back to the fixed beam on the upper edge.
            width=(1.34/1.795 if z<67.05 or abs(z-67.2)<.006 else 1.)
            f=min(1.,max(0.,(79.-z)/9.))
            v.co.y+=f*(new-centre+(y-centre)*(width-1.))
    tower.data.update()


def _trim_walks(scene):
    # Two service pavements and their paint lines ran across the notches.
    o=_first((o for o in scene.objects if o.name.startswith('临水防护及照明')
        and any(c.name.startswith('一线 · 左岸') for c in o.users_collection)),'lane deck')
    _adopt(o)
    b=Batch()
    for mat,vs,ff in _parts(o):
        (xa,xb),(ya,yb),(za,zb)=_bounds(vs)
        if xb-xa>360 and (15.<ya<16. or 55.<ya<56.):
            assert len(vs)==8
            for a,d in ((xa,-164+BEGIN),(-164+END,176+BEGIN),(176+END,xb)):
                b.block(mat,a,d,ya,yb,za,zb)
        else:
            b.add(mat,vs,ff)
    _mesh(None,o.name,b,o)


def _pocket_water(scene,head,base,level):
    """Fill both sides of the gate recess. Each joins the original mitre line."""
    approach='上游' if head=='up' else '下游'
    river=_first((o for o in scene.objects if o.name.startswith('闸首水面 · '+approach)),approach)
    room=_first((o for o in scene.objects if o.name.startswith('闸室 · 一线')),'chamber')
    group=river.users_collection[0]
    fixed=Batch()
    varying=Batch()
    alt=62.10 if head=='up' else 35.
    for t in (-1,1):
        def point(x,r):
            return (x,CY+t*r)
        def seam(r):
            return point(base-.96*math.hypot(1,SLOPE)+(r-ORIGINAL_HEEL)*SLOPE,r)
        a,b,c=base+BEGIN,base+END,base+STAFF_END
        upstream=[point(a,WALL),seam(WALL),seam(SOCKET),point(a,SOCKET)]
        downstream=[seam(WALL),point(c,WALL),point(c,JAMB),point(b,JAMB),
                    point(b,SOCKET),seam(SOCKET)]
        if head=='down':
            upstream,downstream=downstream,upstream
        fixed.xy(river.data.materials[0],upstream,alt-.24,alt)
        varying.xy(room.data.materials[0],downstream,-.24,0.)
    _mesh(group,'闸槽水面 · '+approach,fixed)
    moving=_mesh(group,'闸槽水面 · 一线 · '+LABELS[head],varying)
    moving.parent=level
    moving['passage_slot_water']=head


def _signal_material(head,opened,closing):
    # A visible state marker for the model, not an operational aspect chart.
    m=bpy.data.materials['通航信号 · 停'].copy()
    m.name='通航演示 · '+LABELS[head]+'状态灯'
    bs=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    red=(.97,.026,.006,1.)
    green=(.017,.87,.142,1.)
    bs.inputs['Emission Strength'].default_value=1.2
    for frame,color in ((opened-1,red),(opened,green),(closing-1,green),(closing,red)):
        for socket in (bs.inputs['Base Color'],bs.inputs['Emission Color']):
            socket.default_value=color
            socket.keyframe_insert('default_value',frame=frame)
        m.diffuse_color=color
        m.keyframe_insert('diffuse_color',frame=frame)
    for owner in (m,m.node_tree):
        for fc in owner.animation_data.action.fcurves:
            for p in fc.keyframe_points:
                p.interpolation='CONSTANT'
    return m


def _actuator(group,label,base,t,pivot,leaf):
    """A pinned, two-part hydraulic ram. The rod and barrel retain fixed radii."""
    mats=bpy.data.materials
    steel=mats['闸门 · 铅灰钢']
    strut=mats['钢肋 · 石板蓝']
    zinc=mats['镀锌钢']
    amber=mats['黄黑警示 · 琥珀']
    red=mats['启闭机 · 橘红']
    ruby=mats['门机 · 阴面']
    mirror=mats['液压杆 · 镀铬']
    z=68.57
    # Keep the fixed end inboard of the heel. The piston then extends
    # monotonically and keeps a lever arm until the last degree of swing.
    a=Vector((base+6.,CY+t*18.61,z))
    direction=Vector((-SLOPE,-t,0.)).normalized()
    normal=Vector((1.,-t*SLOPE,0.)).normalized()
    b=Vector((base,CY+t*ORIGINAL_HEEL,z))+direction*2.6+normal*.29
    # Each end is connected to an independent trunnion. Local +X follows the
    # opposite pin. The polished rod overlaps the fixed length barrel inside.
    pins=[]
    for fixed,q in ((True,a),(False,b)):
        pin=Batch()
        bottom=66.79 if fixed else 66.54
        pin.tube(steel, (q.x,q.y,bottom),(q.x,q.y,bottom+.20),.78 if fixed else .618,24)
        pin.tube(strut, (q.x,q.y,bottom+.19), (q.x,q.y,z+.61),.342,18)
        for k in (-.59,.49):
            pin.tube(steel,(q.x,q.y,z+k),(q.x,q.y,z+k+.109),.578,20)
        pin.tube(amber,(q.x,q.y,z+.60),(q.x,q.y,z+.683),.338,14)
        if not fixed:
            pin.beam(steel,(pivot.x,pivot.y,67.42),(q.x,q.y,67.42),.515,.25)
        seat=_mesh(group,label+(' · 油缸固定铰座' if fixed else ' · 门叶动铰座'),pin)
        pin_target=_empty(group,label+(' · 油缸固定点' if fixed else ' · 油缸连接点'),q)
        if not fixed:
            seat.parent=leaf
            seat.location=-pivot
            pin_target.parent=leaf
            pin_target.location=b-pivot
        pins.append(pin_target)

    barrel=Batch()
    barrel.tube(red,(.27,0,0),(5.58,0,0),.468,24)
    barrel.tube(steel,(0,0,-.465),(0,0,.465),.441,20)
    for x in (.29,5.29):
        barrel.tube(ruby,(x,0,0),(x+.245,0,0),.564,24)
    for s in (-.34,.34):
        barrel.tube(steel,(.40,s,.329),(5.35,s,.329),.042,10)
    for i in range(12):
        y1=.51*math.cos(i*math.pi/6.)
        z1=.51*math.sin(i*math.pi/6.)
        barrel.tube(zinc,(5.50,y1,z1),(5.63,y1,z1),.039,6)
    piston=Batch()
    piston.tube(mirror,(.14,0,0),(5.41,0,0),.249,20)
    piston.tube(steel,(0,0,-.46),(0,0,.46),.43,20)
    for i,(batch,name) in enumerate(((barrel,' · 高压油缸'),(piston,' · 活塞杆'))):
        ob=_mesh(group,label+name,batch)
        ob.parent=pins[i]
        c=ob.constraints.new('TRACK_TO')
        c.target=pins[1-i]
        c.track_axis='TRACK_X'
        c.up_axis='UP_Z'
        ob['passage_ram']=leaf['passage_leaf']
        ob['passage_barrel']=not bool(i)


def _heel_seat(group,label,pivot,t,sill,leaf):
    """Round heel post and a matching short stationary rubbing face."""
    steel=bpy.data.materials['闸门 · 铅灰钢']
    gasket=bpy.data.materials['硬橡胶 / 阴缝']
    q=Batch()
    q.tube(steel,(pivot.x,pivot.y,sill+.003),(pivot.x,pivot.y,66.46),1.45,48)
    drum=_mesh(group,label+' · 门轴圆护筒',q)
    drum.parent=leaf
    drum.location=-pivot
    q=Batch()
    points=[(pivot.x+1.456*math.sin(a),pivot.y+t*1.456*math.cos(a))
            for a in [-.36+.06*k for k in range(14)]]
    q.xy(gasket,points+[(points[-1][0],CY+t*SOCKET),
                         (points[0][0],CY+t*SOCKET)],sill,66.643)
    for d in (-1,1):
        y=pivot.y+d*1.26
        q.block(steel,pivot.x+1.21,pivot.x+3.12,y-.365,y+.365,66.735,66.80)
    _mesh(group,label+' · 枕垫与固定止水',q)


def _walk_split(o,group,label,base,t,sill,signal):
    """Extract the moving gangway. Keep the staff and contact light stationary."""
    parts=list(_parts(o))
    walkway=Batch()
    fixed=Batch()
    stop=2*int((65.08-sill)/.91)
    assert parts[stop][0].name.startswith('格栅')
    assert parts[stop+1][0].name.startswith('启闭机')
    assert parts[stop+2][0].name.startswith('液压杆')
    # Replace the static cylinder assembly by _actuator() below.
    start=stop+29
    assert abs(min(v.x for v in parts[start][1])-(base-1))<.002
    count=0
    for i,(mat,pts,faces) in enumerate(parts):
        if i<=stop:
            walkway.add(mat,pts,faces)
        elif i>=start:
            # The straight section of the steel jamb starts after the mitre slot.
            for v in pts:
                v.y+=t*(JAMB-WALL)
                if v.x<base+12.7:
                    v.x=base+END+(v.x-base+1)*(12.7-END)/13.7 if i<=start+6 else v.x
            if i>start+6 and max(v.x for v in pts)<base+END:
                continue    # bolts in the former solid wall
            if mat.name.startswith('通航信号'):
                mat=signal
                count+=1
            fixed.add(mat,pts,faces)
    assert count==1
    _mesh(group,label+' · 固定闸壁、水尺及状态灯',fixed)
    _mesh(group,o.name,walkway,o)


def _leaf(scene, head, base, t, group, frames, signal):
    name=head+('_left' if t>0 else '_right')
    label=LABELS[head]+' · 一线'+('左' if t>0 else '右')
    # Extension collinear with the whole original leaf. It does not change
    # either the line of the closed gate or the meeting line at the centre.
    old=Vector((base,CY+t*ORIGINAL_HEEL,0.))
    delta=Vector((SLOPE,t,0.))*(HEEL-ORIGINAL_HEEL)
    pivot=old+delta
    z0=49.8 if head=='up' else 26.
    leaf=_empty(group,label+' · 旋转轴',pivot)
    leaf['passage_leaf']=name
    leaf['门槽']='门龛与隐藏端轴为运动避让示意，非施工尺寸。'
    leaf.empty_display_size=1.08
    suffix=' · '+str(t)
    word=' · '+('左' if t>0 else '右')
    members=[o for o in group.objects if o.type=='MESH' and
             (o.name.startswith('人字门叶'+word) or
              (o.name.startswith((*MOVING,'顶枢座与端轴 · ','闸顶走道及启闭臂 · '))
               and suffix in o.name))]
    assert len(members)==(10 if head=='up' else 11), (name,[o.name for o in members])
    for o in members:
        _adopt(o)
        if o.name.startswith('顶枢座与端轴'):
            # Align the two stationary bearing lugs with the recess end.
            # This also clears the opening handrail at the back of the slot.
            rotation=Matrix.Rotation(-t*ANGLE,3,'Z')
            for v in o.data.vertices:
                if v.co.x-base < 4.:
                    v.co=pivot+rotation@(v.co-old)
                else:
                    v.co.y+=t*(JAMB-WALL)
            o.data.update()
            continue
        if o.name.startswith('闸顶走道及启闭臂'):
            _walk_split(o,group,label,base,t,z0,signal)
        if o.name.startswith('人字门叶'):
            # Separate the embedded spindle and top cap from the turning
            # shell. The bearing on the original static model was one solid.
            blade,shaft=Batch(),Batch()
            pieces=list(_parts(o))
            assert len(pieces)==6
            for i,(mat,pts,faces) in enumerate(pieces):
                if i<4:
                    blade.add(mat,pts,faces)
                else:
                    shaft.add(mat,[p+delta for p in pts],faces)
            _mesh(group,label+' · 端轴及轴帽',shaft)
            _mesh(group,o.name,blade,o)
        # Keep the hinge and meeting ends rigid. Spread the concealed
        # extension across the first few panel bays back from the heel.
        outward=delta.normalized()
        for v in o.data.vertices:
            # Sliding contact at the sill, without coincident floor faces.
            v.co.z=max(v.co.z,z0+.003)
            u=(old-v.co).dot(outward)
            if u<5.:
                v.co+=delta*min(1.,(5.-u)/3.5)
        o.data.update()
        o.parent=leaf
        o.location=-pivot
    _actuator(group,label,base,t,pivot,leaf)
    _heel_seat(group,label,pivot,t,z0,leaf)
    start,opened,closing,closed=frames
    leaf.rotation_mode='XYZ'
    for frame,angle in ((start,0.),(opened,-t*ANGLE),(closing,-t*ANGLE),(closed,0.)):
        leaf.rotation_euler.z=angle
        leaf.keyframe_insert(data_path='rotation_euler',index=2,frame=frame)
    fc=leaf.animation_data.action.fcurves[0]
    # Horizontal endpoint tangents and exact plateaux. Cubic smoothstep
    # avoids residual creep while the vessel passes through the opening.
    for j,k in enumerate(fc.keyframe_points):
        x,y=k.co
        k.interpolation='BEZIER'
        k.handle_left_type='FREE'
        k.handle_right_type='FREE'
        k.handle_left=(x-(x-frames[j-1])/3. if j else x-1,y)
        k.handle_right=(x+(frames[j+1]-x)/3. if j<3 else x+1,y)
    fc.update()
    leaf.animation_data.action.name=label+' · 开启与关闭'
    return leaf


def install(scene, times):
    """Rig just the first lane. Call once after installing the water datum."""
    assert not any('passage_leaf' in o for o in scene.objects)
    level=_first((o for o in scene.objects if o.get('passage_level',False)),'water datum')
    _trim_walks(scene)
    out={}
    for head,base,sill in (('up',-164.,49.8),('down',176.,26.)):
        group=_first((c for c in scene.collection.children_recursive
                      if c.name.startswith(LABELS[head]+' · 一线')),head)
        frames=(*times[head+'_open'],*times[head+'_close'])
        assert all(a<b for a,b in zip(frames,frames[1:])),frames
        _trim_piers(scene,head,base,sill)
        _pocket_water(scene,head,base,level)
        lamp=_signal_material(head,frames[1],frames[2])
        for t in (-1,1):
            leaf=_leaf(scene,head,base,t,group,frames,lamp)
            out[leaf['passage_leaf']]=leaf
    scene['人字门运动']='一线人字门、门槽和液压杆联动。门轴后座、门龛、局部门机基础和时序按动画避让估计，灯色仅表示模型状态。'
    return out

