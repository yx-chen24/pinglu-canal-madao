"""A cropped outlet zone from scene 01. Both cover assemblies are moved only in this scene."""
from detail import *
import bmesh

def exploded(s,settings,camera):
    main=s
    s=bpy.data.scenes.new('03 ｜闸底出水孔与消能盖板分解')
    settings(s)
    bpy.context.window.scene=s
    s['说明']='从一线闸室截取 X = 8.25 至 62.25 m。盖板为观察孔口而分离，虚线指向原位。尺寸取自输水系统论文表 1。'
    def folder(name):
        g=bpy.data.collections.new(name);s.collection.children.link(g);return g
    bodies=folder('分解图 · 闸底实体')
    covers=folder('分解图 · 盖板及裙梁')
    labels=folder('分解图 · 标注与投影线')
    cen=Vector((35.25,37,22.7))
    s.camera=camera(s,'P ｜出水孔与消能盖板',cen+Vector((111,-116,116)),cen,92)
    rot=s.camera.rotation_euler.to_quaternion()
    def place(u,v,d=66):return cen+rot@Vector((u,v,d))
    def source(prefix):
        return next(o for o in main.objects if o.name.startswith(prefix) and '一线' in o.users_collection[0].name)
    def part(obj,group,name,y0,y1,delta=(0,0,0)):
        bm=bmesh.new();bm.from_mesh(obj.data)
        for point,normal in [((8.25,0,0),(-1,0,0)),((62.25,0,0),(1,0,0)),((0,y0,0),(0,-1,0)),((0,y1,0),(0,1,0))]:
            res=bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),
                  plane_co=point,plane_no=normal,clear_outer=True,dist=.0001)
            es=[q for q in res['geom_cut'] if isinstance(q,bmesh.types.BMEdge) and q.is_valid and q.is_boundary]
            if es:
                rr=bmesh.ops.holes_fill(bm,edges=es,sides=0)
                for f in rr['faces']:
                    f.material_index=0
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        me=bpy.data.meshes.new(name);bm.to_mesh(me);bm.free();me.update()
        assert me.polygons
        for m in obj.data.materials:me.materials.append(deep if group==covers and m==conc else m)
        q=bpy.data.objects.new(name,me);group.objects.link(q);q.location=delta
        q['分解位移 XYZ']=list(delta)
        mod=q.modifiers.new('切面倒角','BEVEL');mod.width=.027;mod.segments=2;mod.harden_normals=True
        return q
    part(source('底板及闸底纵支廊道'),bodies,'分解图 · 四区段之一，双排各 12 孔',22,52)
    slab=source('四区段出水孔与消能盖板')
    guide=mat('投影 · 铜橙','b35627',.74)
    ink=mat('分解标注 · 海军蓝','102c41',.86)
    teal=mat('分解标注 · 青蓝','05535d',.85)
    lines=Batch()
    for i,(y,d) in enumerate(((28.5,Vector((0,-14.6,4.5))),(45.5,Vector((0,4.5,9.5))))):
        part(slab,covers,'分解图 · 消能盖板 '+str(i+1),y-4,y+4,tuple(d))
        for x in (8.41,62.09):
            for j in (-1,1):
                a=Vector((x,y+j*2.82,25.04))
                for k in range(13):lines.tube(guide,a+d*k/13,a+d*(k+.48)/13,.044,6)
    fontpath=next((q for q in [os.getenv('MADAO_FONT',''),'C:/Windows/Fonts/simhei.ttf','C:/Windows/Fonts/msyh.ttc'] if os.path.isfile(q)),None)
    if fontpath:
        font=bpy.data.fonts.load(fontpath)
        letters=[]
        def tag(t,sub,u,v,target):
            dest=rot.inverted()@(Vector(target)-cen)
            letters.append(mesh_text(labels,t,place(u,v),rot,2.13,ink,font))
            letters.append(mesh_text(labels,sub,place(u,v-2.27),rot,1.55,teal,font))
            end=u+(-1 if u>0 else 1)*8
            lines.tube(ink,place(end,v-1),place(dest.x,v-1),.057,8)
            lines.tube(ink,place(dest.x,v-1),place(dest.x,dest.y),.057,8)
            lines.tube(ivory,place(dest.x,dest.y,66.1),place(dest.x,dest.y,66.2),.43,14)
            lines.tube(guide,place(dest.x,dest.y,66.21),place(dest.x,dest.y,66.24),.29,14)
        tag('消能盖板','抬起展示孔口',-35,25,(17.2,50,35.5))
        tag('闸底出水孔','5.00 × 0.22 m',-35,-15,(28.5,28.5,25))
        tag('出水支廊道','5.0 × 5.5 m',35,13,(62.25,45.5,20))
        tag('纵支廊道','6.0 × 9.5 m',35,-17,(62.25,37,17.7))
        to_mesh(letters)
        if not font.users:bpy.data.fonts.remove(font)
    me=bpy.data.meshes.new('分解图 · 导线');me.from_pydata(lines.v,[],lines.f)
    for m in lines.ms:me.materials.append(m)
    me.polygons.foreach_set('material_index',lines.ids);me.update()
    obj=bpy.data.objects.new('分解图 · 导线',me);labels.objects.link(obj);obj.visible_shadow=False
    return s
