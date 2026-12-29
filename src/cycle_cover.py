"""06 场景的逐孔消能盖板。05 的尺寸与构造由 cycle_model.cover 统一定义。
沿用 06 原对象的材质、父级、动画及修改器，仅替换本场景的网格。
"""
from pathlib import Path
import sys
import bpy

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from cycle_model import Part, cover, HEX, ICE


def _centres(section):
    # The 34 m teaching section has only eight representative outlets per bank.
    if section:
        return [(j - 3.5) * 4.5 for j in range(8)]
    return [u + (j - 5.5) * 4.5 for u in (-105.75, -35.25, 35.25, 105.75)
            for j in range(12)]


def patch(sc):
    if not sc.name.startswith('06 '):
        raise ValueError('只能用于 06 双向通航场景')
    group = [o for o in sc.objects if o.type == 'MESH' and '四区段出水孔与消能盖板' in o.name]
    assert len(group) == 3 and all(o.users_scene == (sc,) for o in group)
    counts = {}
    for ob in group:
        cut = ob.name.startswith('动态剖段 /')
        sign = 1 if ob.data.vertices[0].co.y > 0 else -1
        key = '动态横剖' if cut else ('一线' if sign > 0 else '二线')
        assert key not in counts
        xs = _centres(cut)
        part = Part(3, key)
        for y in (28.5, 45.5):
            for x in xs:
                cover(part, x, sign * y)
        # The existing 06 object shares a mesh with earlier scenes.
        # Make a fresh datablock and leave the source materials unmodified.
        grey, shade = ob.data.materials
        mesh = bpy.data.meshes.new('双向 / ' + key + ' · 逐孔横置消能盖板')
        mesh.from_pydata(part.v, [], part.f)
        mesh.materials.append(grey)
        mesh.materials.append(shade)
        mesh.polygons.foreach_set('material_index', [int(c != HEX(ICE)) for c in part.c])
        mesh.update()
        assert not mesh.validate()
        ob.data = mesh
        counts[key] = 2 * len(xs)
        ob['逐孔横置盖板'] = counts[key]
        ob['消能盖板说明'] = ('逐孔横置参照现场航拍。板面高程 26.00 m，裙梁底高程 25.45 m。'
                         '支墩、锚固及板厚按示意构造。')
    assert counts == {'一线':96, '二线':96, '动态横剖':16}
    print('06 逐孔消能盖板', counts, flush=True)
    return counts


def align_originals():
    """Keep the previous views and placements, replacing only the cap meshes
    and the dependent leaders in the exploded drawing. Safe to call again."""
    from mathutils import Vector
    from form import Batch
    def setup(o,pts):
        p=Part(3,'横置盖板')
        for x,y in pts:cover(p,x,y)
        me=bpy.data.meshes.new('逐孔横板 / '+o.name)
        me.from_pydata(p.v,[],p.f)
        for mat in o.data.materials:me.materials.append(mat)
        me.polygons.foreach_set('material_index',[int(c!=HEX(ICE) and len(me.materials)>1) for c in p.c])
        me.update()
        assert not me.validate()
        o.data=me
        o['逐孔横置盖板']=len(pts)
    for s in bpy.data.scenes:
        if not s.name.startswith(('01 ','02 ','03 ','04 ')):continue
        for o in s.objects:
            if '四区段出水孔与消能盖板' in o.name:
                sign=1 if o.data.vertices[0].co.y>0 else -1
                crop=s.name.startswith('02 ') or o.name.startswith('动态剖段 /')
                setup(o,[(x,sign*y) for y in (28.5,45.5) for x in _centres(crop)])
            if s.name.startswith('03 ') and o.name.startswith('分解图 · 消能盖板 '):
                y=28.5 if o.name.endswith('1') else 45.5
                setup(o,[(35.25+(j-5.5)*4.5,y) for j in range(12)])
        if not s.name.startswith('03 '):continue
        ob=next(o for o in s.objects if o.name=='分解图 · 导线')
        palette=list(ob.data.materials)
        guide,ink,ivory=palette
        lines=Batch()
        for y,d in ((28.5,Vector((0,-14.6,4.5))),(45.5,Vector((0,4.5,9.5)))):
            for x in (10.5,60.):
                for j in (-1,1):
                    a=Vector((x,y+j*2.82,25.04))
                    for k in range(13):lines.tube(guide,a+d*k/13,a+d*(k+.48)/13,.044,6)
        cen=Vector((35.25,37,22.7))
        rot=s.camera.rotation_euler.to_quaternion()
        def place(u,v,d=66):return cen+rot@Vector((u,v,d))
        for u,v,target in [(-35,25,(19.5,50,35.5)),(-35,-15,(28.5,28.5,25)),(35,13,(62.25,45.5,20)),(35,-17,(62.25,37,17.7))]:
            dest=rot.inverted()@(Vector(target)-cen)
            end=u+(-1 if u>0 else 1)*8
            lines.tube(ink,place(end,v-1),place(dest.x,v-1),.057,8)
            lines.tube(ink,place(dest.x,v-1),place(dest.x,dest.y),.057,8)
            lines.tube(ivory,place(dest.x,dest.y,66.1),place(dest.x,dest.y,66.2),.43,14)
            lines.tube(guide,place(dest.x,dest.y,66.21),place(dest.x,dest.y,66.24),.29,14)
        me=bpy.data.meshes.new('逐孔横板 / 分解图 · 导线')
        me.from_pydata(lines.v,[],lines.f)
        for mat in lines.ms:me.materials.append(mat)
        me.polygons.foreach_set('material_index',lines.ids);me.update()
        ob.data=me
    print('COVERS ALIGNED',flush=True)
