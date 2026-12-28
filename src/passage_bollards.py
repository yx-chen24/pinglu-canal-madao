"""Wall recesses and moving bollards for the descending vessel, local metres.

Call install(scene, water_obj) on an independent animation copy.  Only lane one
is adapted.  The 34.95 m lower edge allows a small overlap below the final
35.00 m waterline.  The fixed number plates are raised 0.31 m in this
illustration so the upper carriage cannot touch them at the starting level.
"""
import bpy
from mathutils import Matrix, Vector
from types import FunctionType

BASE=34.95
RISE=.31
CENTRE='中墩 · 40 m'
FLOOR='底板及闸底纵支廊道'
WALL='消落带、施工缝及壁龛'
FIXED='浮式系船柱与检修梯'
RAILS='闸墙 · 镶嵌护舷与轨道'
CARR='一线 · 浮式系船柱与滑车'
POCKET='一线 · 系船井与梯槽水面'

def _templates():
    # Reuse the independent static model's materials rather than creating
    # duplicate shaders. Use a local batch receiver, never form.flush().
    import form
    create=form.mat
    def existing(name,*a,**kw):
        return bpy.data.materials.get(name) or create(name,*a,**kw)
    try:
        form.mat=existing
        import lock_parts
    finally:
        form.mat=create
    return form,lock_parts

def _mesh(batch,name):
    me=bpy.data.meshes.new(name+' · 通航')
    me.from_pydata(batch.v,[],batch.f)
    for m in batch.ms:me.materials.append(m)
    me.polygons.foreach_set('material_index',batch.ids)
    me.update()
    if me.validate(verbose=False):raise RuntimeError('invalid generated mesh: '+name)
    return me

def install(scene, water_obj):
    if any(o.get('passage_bollards') for o in scene.objects):
        raise RuntimeError('Bollards have already been installed in this scene.')
    if water_obj.parent or water_obj.type!='EMPTY' or water_obj.name not in scene.objects:
        raise ValueError('water_obj must be the unparented animated water-level empty')
    def own(o):
        if len(o.users_scene)>1:raise RuntimeError('Shared animation object: '+o.name)
        return o
    def find(name):
        matches=[o for o in scene.objects if o.type=='MESH' and o.name.startswith(name)
                 and (name==CENTRE or sum(p[1] for p in o.bound_box)>0)]
        if len(matches)!=1:raise RuntimeError((name,[o.name for o in matches]))
        return own(matches[0])
    objects={n:find(n) for n in (CENTRE,FLOOR,WALL,FIXED,RAILS)}
    signs=[]
    for o in scene.objects:
        if o.type!='MESH' or not o.name.startswith('标识'):continue
        x,y,z=o.matrix_world.translation
        if (abs(z-65.35)<.002 and min(abs(y-20.268),abs(y-53.732))<.002 and
            abs(x-16.5*round(x/16.5))<.002):
            signs.append(own(o))
    if len(signs)!=34:raise RuntimeError('expected 34 original number plates, found '+str(len(signs)))
    form,parts=_templates()
    stock={k:form.Batch() for k in (*objects,CARR,POCKET)}
    chamber_mat=bpy.data.materials.get('闸室水面 · 墙间静水') or parts.aqua
    columns=set()
    well_count=0
    class Receiver(form.Batch):
        """Route each complete piece before it is merged with the wall."""
        def __init__(self,name):
            super().__init__()
            self.name=name
        def add(self,paint,pts,faces):
            nonlocal well_count
            dest=self.name
            z0=min(p[2] for p in pts)
            z1=max(p[2] for p in pts)
            u=(min(p[0] for p in pts)+max(p[0] for p in pts))*.5
            near=16.5*round(u/16.5)
            if dest==WALL:
                if paint==parts.aqua:
                    # Give each pocket a flush top at local Z=0.
                    pts=[(x,y,z-z1) for x,y,z in pts]
                    paint=chamber_mat
                    dest=POCKET
                    well_count+=1
                elif paint==parts.wet:
                    # chamber_face was written for stages above 37 m. At a
                    # lower stage, trim the wet strip and omit the inverted
                    # second box, leaving the track recess clear.
                    if z0>34.5:return
                    pts=[(x,y,min(z,BASE+.016)) for x,y,z in pts]
            elif dest==FIXED and abs(u-near)<.75:
                if z1<BASE+3.025:
                    dest=CARR
                    columns.add((near,1 if pts[0][1]>37 else -1))
                    pts=[(x,y,z-BASE) for x,y,z in pts]
                elif z0>64.82 and z1<65.88:
                    pts=[(x,y,z+RISE) for x,y,z in pts]
            stock[dest].add(paint,pts,faces)
    receivers={k:Receiver(k) for k in (WALL,FIXED,RAILS)}
    ignore=form.Batch()
    def receive(path,name,bevel=0):
        # The platforms, caps and ladders outside the exposed leaf already
        # exist. The untouched right-side floor stays in its original mesh.
        if name in receivers:return receivers[name]
        if name==FLOOR and path=='lane1':return stock[FLOOR]
        return ignore
    def local(fn):
        return FunctionType(fn.__code__,dict(fn.__globals__,batch=receive),fn.__name__,fn.__defaults__)
    conduits=local(parts.conduits)
    facing=local(parts.chamber_face)
    # A single central-pier object spans both lines, so reproduce the
    # opposite half using the original second-line reference level.
    conduits('lock','lane1',141,1,stock[CENTRE],False,BASE)
    conduits('lock','lane2',141,-1,stock[CENTRE],False,38.2)
    for y,t in ((20,1),(54,-1)):facing('lane1',y,t,BASE,141)
    if len(columns)!=34 or well_count!=78:
        raise RuntimeError(('unexpected numbers of bollards or recessed water faces',len(columns),well_count))
    top=max(z for x,y,z in stock[CARR].v)
    clearance=64.836+RISE-62.1-top
    if not (.025<=clearance<.5):raise RuntimeError(('placard interference',clearance))
    meshes={k:_mesh(v,k) for k,v in stock.items()}
    for name,o in objects.items():
        old=o.data
        o.data=meshes[name]
        if old.users==0:bpy.data.meshes.remove(old)
    for o in signs:o.location.z+=RISE
    fixed=objects[FIXED]
    fixed.name='一线 · 固定检修梯与号码牌底座'
    result={}
    for key,title,tag in (('carriages',CARR,'passage_bollards'),('pockets',POCKET,'passage_pockets')):
        o=bpy.data.objects.new(title,meshes[title])
        collection=next(c for c in fixed.users_collection if c in scene.collection.children_recursive or c==scene.collection)
        collection.objects.link(o)
        o.parent=water_obj
        # Account for a possible nonzero horizontal origin of the controller.
        o.matrix_parent_inverse=Matrix.Translation((-water_obj.location.x,-water_obj.location.y,0))
        o[tag]=True
        result[key]=o
    result['carriages']['滑车数量']=len(columns)
    result['carriages']['最高水位至标牌余隙_m']=round(clearance,5)
    result['pockets']['壁龛水面数量']=well_count
    bpy.context.view_layer.update()
    print('BOLLARDS',len(columns),'POCKETS',well_count,'SIGN MARGIN',round(clearance,5),flush=True)
    return result
