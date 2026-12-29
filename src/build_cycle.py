"""Open previous Madao.blend and write a separate *staged* project.
Blender 4.5. No drivers, startup handlers, downloads or external asset paths.
"""
import bpy,sys,os
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cycle_model import *
from cycle_surface import _series, _xyz, build as exterior
from cycle_cover import patch
from mathutils import Vector
from passage_timing import frame

@lru_cache(None)
def material(c):
    m=bpy.data.materials.new('输水 / %02x%02x%02x'%tuple(c))
    rgba=[(x/255)**2.2 for x in c]+[1.]
    m.diffuse_color=rgba;m.use_nodes=True
    bsdf=m.node_tree.nodes.get('Principled BSDF')
    bsdf.inputs['Base Color'].default_value=rgba
    bsdf.inputs['Roughness'].default_value=.46
    if tuple(c) in (HEX(YELL),HEX(MINT)):
        bsdf.inputs['Emission Color'].default_value=rgba
        bsdf.inputs['Emission Strength'].default_value=1.9
    return m
def mesh(group,p):
    me=bpy.data.meshes.new(p.name)
    me.from_pydata(p.v,[],p.f)
    colors=list(dict.fromkeys(p.c)); ids={c:i for i,c in enumerate(colors)}
    for c in colors:me.materials.append(material(c))
    me.polygons.foreach_set('material_index',[ids[c] for c in p.c])
    me.update()
    o=bpy.data.objects.new(p.name,me)
    group.objects.link(o)
    if p.meta:o['核对依据']=p.meta
    if p.motion:o['cycle_motion']=p.motion
    return o

def visibility(o,changes):
    steps=[]
    for f,val in changes:
        if not steps or val!=steps[-1][1]:steps.append((f,val))
    if len(steps)==1 and not steps[0][1]:return
    for key in ('hide_render','hide_viewport'):_series(o,key,steps,mode='CONSTANT')

def rig(o,p):
    visibility(o,[(frame(s[0]),not show(p,s[0],s[1])) for s in SHOTS])
    m=p.motion
    if not m:return
    if m[0]=='w' or m[0]=='v':
        fs=[f for a in [35,125] for f in range(frame(a),frame(a+20)+1)]
    elif m[0]=='g':fs=[1]+[f for a,b in [(10,15),(29.5,34.5),(55.5,61.5),(80,86),(94,100),(118.5,124.5),(145.5,150.5),(165,170)] for f in range(frame(a),frame(b)+1)]
    elif m[0]=='s':fs=range(1,2701) if m=='s0' else range(2701,5401)
    data=[(f,pose(m,(f-1)/30)) for f in fs]
    _xyz(o,'location',[(f,v[:3]) for f,v in data])
    if m[0] in 'sg':_series(o,'rotation_euler',[(f,v[3]) for f,v in data],2)
    if m=='w2':_series(o,'scale',[(f,v[4]) for f,v in data],1)

def markflows(group,model):
    route=flowdirs(model)
    P=arrow()
    av=np.array(P.v,'f4')
    for start,k in cs.EVENTS:
        arrays=[]
        # Repeating one-second spatial phase, evaluated on the original frame grid.
        # Inactive arrow slots shrink to zero at a route boundary.
        lookup={}
        for j in range(30):
            mat={}
            for i,m,pos,d,r in markers(route,start+2+j/30):
                u=np.array([-d[1],d[0],0]) if abs(d[2])<.99 else np.array([1.,0.,0.])
                u/=np.linalg.norm(u)
                mat[i,m]=(av@np.stack([d,u,np.cross(d,u)]))*r+pos
                lookup[i,m]=pos
            arrays.append(mat)
        points=np.empty((30,len(lookup)*len(av),3),'f4')
        for n,key in enumerate(lookup):
            for j,mat in enumerate(arrays):
                points[j,n*len(av):(n+1)*len(av)]=mat.get(key,lookup[key])
        p=Part(10,('蓄水 / ' if start<50 else '下泄 / ' if start==50 else '回灌 / ' if start<140 else '补水 / ')+PHASES[k]+' · '+str(start)+' s')
        p.v=points[0].tolist()
        p.f=[tuple(n*len(av)+i for i in f) for n in range(len(lookup)) for f in P.f]
        p.c=[HEX(YELL if start<90 else MINT)]*len(p.f)
        o=mesh(group,p)
        o['epoch']=start
        o['说明']='箭头表示选通水路与水流方向，移动速度及个数不代表测量值。'
        visibility(o,[(1,True),(frame(start)+1,False),(frame(start+5),True)])
        for j in range(30):
            key=o.shape_key_add(name='相位 %02d'%j,from_mix=False)
            key.data.foreach_set('co',points[j].ravel())
            key.interpolation='KEY_LINEAR'
        keys=o.data.shape_keys;keys.use_relative=False
        _series(keys,'eval_time',[(frame(start)+j,10*(j%30)) for j in range(151)])
        o.show_in_front=True

def shotcam(sc):
    data=bpy.data.cameras.new('透视演示 · 正交')
    data.type='ORTHO';data.clip_start=1;data.clip_end=3200
    cam=bpy.data.objects.new('输水透视 · 自动机位',data)
    sc.collection.objects.link(cam);sc.camera=cam
    loc=[];rot=[];width=[]
    for s in SHOTS:sc.timeline_markers.new(s[-1],frame=frame(s[0]))
    for f in range(1,END*30+1):
        pos,az,el,w,v,_=camera((f-1)/30.)
        x,y,z=pos
        d=1050.
        loc.append((f,(x+d*sin(az)*cos(el),y-d*cos(az)*cos(el),z+d*sin(el))))
        rot.append((f,(pi/2-el,0.,az)))
        width.append((f,w))
    _xyz(cam,'location',loc);_xyz(cam,'rotation_euler',rot)
    _series(data,'ortho_scale',width)

def engineering():
    sc=bpy.data.scenes.new('05 ｜地下输水 · 双向透视')
    sc.world=bpy.data.worlds.new('剖视深海蓝底');sc.world.color=(.01,.032,.052)
    sc.render.engine='BLENDER_WORKBENCH';sc.render.fps=30;sc.render.fps_base=1.
    sc.frame_start=1;sc.frame_end=END*30
    sc.render.resolution_x=1920;sc.render.resolution_y=1080;sc.render.resolution_percentage=100
    sc.render.filepath='//输水序列/流向_'
    sc.render.image_settings.file_format='PNG'
    sc.view_settings.view_transform='Standard'
    sc.sync_mode='FRAME_DROP'
    sh=sc.display.shading
    sh.light='STUDIO';sh.color_type='MATERIAL';sh.show_cavity=True;sh.cavity_type='BOTH'
    sh.show_object_outline=False;sh.background_type='WORLD';sh.show_specular_highlight=True
    sc.display.render_aa='8'
    sc['阅读']='0–180 秒双向循环，180–225 秒九处结构特写。选择时间轴标记可定位。深色部分为切开的水路，金黄下行，薄荷色上行。'
    sc['模型范围']='一线结构透视。几何采用水力论文特征断面，位置以中墩半幅为原点，廊道转接、孔口线形及设备布置示意。'
    sc['数据依据']='《高水头省水船闸输水系统研究》图3、表1与《马道枢纽平面布置》图2、3，详见项目 references/输水考证。'
    sc['动画']='水位按简化库容与重力交换计算。水路箭头只用来辨别方向，省略实际调度、等待与水力瞬态。'
    g=[]
    for name in GROUPS:
        c=bpy.data.collections.new('05 / '+name);g.append(c);sc.collection.children.link(c)
    m=Model()
    for p in m.parts:rig(mesh(g[p.g],p),p)
    markflows(g[10],m)
    shotcam(sc)
    sc.frame_set(1)
    return sc

def main():
    target=Path(sys.argv[sys.argv.index('--')+1]).resolve()
    assert target.suffix=='.blend' and not target.exists()
    win=bpy.context.window
    orig=win.scene
    original_views=[(space,space.camera,space.region_3d.view_perspective) for a in win.screen.areas if a.type=='VIEW_3D' for space in [a.spaces.active]]
    assert not any(s.name.startswith(('05 ','06 ')) for s in bpy.data.scenes)
    print(cs.verify(),flush=True)
    eng=engineering()
    print('05 BUILT',len(eng.objects),flush=True)
    site=exterior()
    patch(site)
    from cycle_cover import align_originals
    align_originals()
    site.frame_set(1)
    win.scene=orig
    for space,cam,persp in original_views:
        space.camera=cam;space.region_3d.view_perspective=persp
    note=bpy.data.texts.new('05-06 ｜双向过闸与水路说明')
    note.write(eng['阅读']+'\n'+eng['模型范围']+'\n'+eng['数据依据']+'\n'+eng['动画']+'\n06 展示两艘船分次下行、上行。时间轴 1–5400，闸底盖板按实拍逐孔横置。01–04 机位保留，盖板已同步。\n')
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True,relative_remap=False)
    print('STAGED',target,len(bpy.data.scenes),flush=True)
if __name__=='__main__':main()
