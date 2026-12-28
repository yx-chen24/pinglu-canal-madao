from palette import *
import os
from mathutils import Quaternion
def mesh_text(group,text,place,rot,sz,color,font=None,thick=.01):
    cu=bpy.data.curves.new("标注",type='FONT')
    if font:cu.font=font
    cu.body=text;cu.align_x='CENTER';cu.align_y='CENTER'
    cu.size=sz;cu.extrude=thick;cu.resolution_u=5;cu.fill_mode='BOTH'
    obj=bpy.data.objects.new("标识 · "+text,cu)
    group.objects.link(obj)
    obj.rotation_mode='QUATERNION';obj.rotation_quaternion=rot;obj.location=place
    obj.visible_shadow=False
    cu.materials.append(color)
    return obj
def to_mesh(items):
    dg=bpy.context.evaluated_depsgraph_get();bpy.context.view_layer.update()
    for obj in items:
        cu=obj.data
        m=bpy.data.meshes.new_from_object(obj.evaluated_get(dg),depsgraph=dg)
        o=bpy.data.objects.new(obj.name,m);o.matrix_world=obj.matrix_world.copy()
        obj.users_collection[0].objects.link(o)
        o.visible_shadow=False
        bpy.data.objects.remove(obj,do_unlink=True);bpy.data.curves.remove(cu)
def signs():
    g=coll('01 双线船闸/系船柱标牌')
    items=[]
    for s in [-1,1]:
        for k,sign in [(20,1),(54,-1)]:
            y=k*s;t=s*sign
            q=Vector((0,t,0)).to_track_quat('Z','Y')
            for i in range(17):
                items.append(mesh_text(g,'%02d'%(i+1),(16.5*(i-8),y+t*.268,65.35),q,.76,ivory))
    to_mesh(items)
def extras():
    path='05 工作阀与管理建筑'
    b=batch(path,'检修钢梯、安全栏和阀室门')
    for s in [-1,1]:
        for x,y,z,l,w in [(0,s*97,66.8,23,11),(-178,s*80,66.8,15,11.5),(176,s*80,66.8,15,11.5),(-181,s*6,66.8,10,7),(176,s*6,66.8,10,7)]:
            u=x+l*.5+.55
            b.box(steel,(u,y,z+1.32),(.17,1.87,2.65))
            for d in [-1,1]:
                b.box(grille,(u+.12,y+.44*d,z+1.3),(.11,.81,2.47))
                b.box(window,(u+.193,y+.44*d,z+1.67),(.06,.68,.93))
            b.box(light,(u+.53,y,z+2.98),(1.63,2.98,.19))
            b.box(light,(u+.57,y,z+.09),(1.36,2.32,.18))
        for x in (-135,135):
            k=1 if x<0 else -1
            steps(b,(x,s*62.3),(x+k*15.15,s*64.4),66.8,58.48,2)
            b.box(conc,(x+k*15.15,s*87.6,58.04),(3,48.4,.88))
            for side in [-1,1]:
                rails(b,(x+k*15.15+side*1.42,s*65.6),(x+k*15.15+side*1.42,s*110.85),58.48,paint=steel)
            for y in [65,77,89,101,110]:
                b.tube(conc,(x+k*15.15,y*s,48.6),(x+k*15.15,y*s,57.62),.67,12)
        # Keep the clear area between the upper and lower crane tracks open.
        for x in (-156,155):
            for i in range(23):
                b.box(gold if i%2 else steel,(x-11+i,s*99,66.92),(.98,.29,.24))

def annotate(s):
    bpy.context.window.scene=s
    font_path=next((q for q in [os.getenv('MADAO_FONT',''),'C:/Windows/Fonts/simhei.ttf','C:/Windows/Fonts/msyh.ttc'] if os.path.isfile(q)),None)
    if not font_path:print('No Chinese font available. Section labels omitted.');return
    font=bpy.data.fonts.load(font_path)
    g=bpy.data.collections.new('剖段标注 · 可隐藏');s.collection.children.link(g)
    cam=s.camera;rot=cam.rotation_euler.to_quaternion()
    center=Vector((0,86,37))
    def p(x,y,d=92):return center+rot@Vector((x,y,d))
    ink=mat('图注 · 深蓝','123544',.8)
    accent=mat('图注 · 深青','075451',.63)
    tickets=[]
    b=Batch()
    for title,subtitle,x,y,target in [
        ('船闸闸室','有效宽 34 m',-50,37,(17,37,49)),
        ('一级省水池','池底 48.65 m',-6,37,(17,83,50)),
        ('二级省水池','池底 43.60 m',52,37,(17,142,46)),
        ('闸底纵支廊道','6.0 × 9.5 m',-55,-40,(17,37,17.75)),
        ('三级省水池','池底 38.55 m',-5,-40,(17,86,39.4)),
        ('叠合池顶板','板厚 1.80 m',49,-40,(17,105,47.75))]:
        sign=1 if y>0 else -1
        tickets.append(mesh_text(g,title,p(x,y),rot,4.35,ink,font))
        tickets.append(mesh_text(g,subtitle,p(x,y-4.42),rot,3.08,accent,font))
        dest=rot.inverted()@(Vector(target)-center);tx,ty=dest.x,dest.y
        h=(y-8.3 if y>0 else y+4.32)
        mid=h-sign*max(1,min(8,abs(x-tx)*.46))
        path=[(x,h),(x,mid),(tx,mid),(tx,ty)]
        for a,c in zip(path,path[1:]):
            if (Vector(a)-Vector(c)).length>.03:
                b.tube(ink,p(*a),p(*c),.133,8)
        b.tube(ivory,p(tx,ty,92.15),p(tx,ty,92.25),.89,18)
        b.tube(accent,p(tx,ty,92.26),p(tx,ty,92.33),.59,18)
    to_mesh(tickets)
    me=bpy.data.meshes.new('标引线');me.from_pydata(b.v,[],b.f)
    for m in b.ms:me.materials.append(m)
    me.polygons.foreach_set('material_index',b.ids)
    me.update()
    o=bpy.data.objects.new('标引线',me);g.objects.link(o);o.visible_shadow=False
    if not font.users:bpy.data.fonts.remove(font)

