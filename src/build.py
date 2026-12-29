"""Rebuild the Madao study. Run with Blender 4.5 LTS using --background --factory-startup."""
from pathlib import Path
import sys,math,bpy,os,json
sys.dont_write_bytecode=True
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root/'src'))
from land import *
from weather import daylight,finish_surfaces
from machinery import machines
from exploded import exploded
from aprons import apron_details
from vessel import build_vessel
from bridge import build_bridge
from gantry import gantry
from barge import mooring
from markers import add_markers
from jiuzhou import distant_bridge
from detail import extras,signs,annotate

def camera(s,name,eye,focus,width,lens=52):
    cam=bpy.data.cameras.new(name);cam.lens=lens;cam.clip_start=.15;cam.clip_end=13500
    o=bpy.data.objects.new(name,cam)
    if s==scene:coll('00 预设视角与光照').objects.link(o)
    else:s.collection.objects.link(o)
    o.location=eye;o.rotation_euler=(Vector(focus)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
    if width:cam.type='ORTHO';cam.ortho_scale=width
    return o
def settings(s):
    s.unit_settings.system='METRIC';s.unit_settings.length_unit='METERS'
    s.render.engine='CYCLES';s.cycles.samples=64;s.cycles.use_denoising=True
    # Preserve the interactive GPU preset on local rebuilds only.
    from madao_preview import TARGET, configure_scene
    if '--local-gpu' in sys.argv or os.path.normcase(str(root/'output'/'Madao.blend')) == TARGET:
        configure_scene(s)
    s.cycles.max_bounces=5;s.cycles.diffuse_bounces=2;s.cycles.glossy_bounces=2
    s.cycles.sample_clamp_indirect=3
    s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.denoising_use_gpu=True
    s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
    s.render.resolution_x=2160;s.render.resolution_y=1440;s.render.resolution_percentage=100
    s.view_settings.view_transform='AgX'
    s.view_settings.look='AgX - Medium High Contrast'
    s.view_settings.exposure=.12
    w=bpy.data.worlds.new('日光与天光');s.world=w;w.use_nodes=True
    w.node_tree.nodes.get("Background").inputs['Color'].default_value=(.66,.801,1.,1)
    w.node_tree.nodes.get("Background").inputs['Strength'].default_value=.6
    sun=bpy.data.lights.new('日照','SUN');sun.energy=4.45;sun.color=(1.,.904,.77);sun.angle=.095
    o=bpy.data.objects.new('西南日光',sun)
    if s==scene:coll('00 预设视角与光照').objects.link(o)
    else:s.collection.objects.link(o)
    o.rotation_euler=Vector((-.65,.59,-1.05)).to_track_quat('-Z','Y').to_euler()
    if s!=scene:
        o.rotation_euler=Vector((-.84,-.41,-.78)).to_track_quat('-Z','Y').to_euler()
        sun.angle=.19
        w.node_tree.nodes.get('Background').inputs['Strength'].default_value=1.25

def section():
    s=bpy.data.scenes.new('02 ｜闸室与三级省水池剖段')
    settings(s);s.render.resolution_x=2400;s.render.resolution_y=1272
    unit=bpy.data.collections.new('单线剖段 · 图 2');s.collection.children.link(unit)
    # Reuse engineering profile, isolate left half. A real short segment, not a render mask.
    section_body(True)
    for (p,l,bevel),b in list(groups.items()):
        if not b.f or '右岸' in p or '二线' in l:continue
        # Only positive bank and half central pier. Common middle pier is trimmed at y=0.
        m=bpy.data.meshes.new(l);m.from_pydata(b.v,[],b.f)
        for ma in b.ms:m.materials.append(ma)
        m.polygons.foreach_set('material_index',b.ids)
        m.update()
        if min(v.co.y for v in m.vertices)<-.001:
            import bmesh
            bm=bmesh.new();bm.from_mesh(m)
            res=bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=.0001,
                  plane_co=(0,0,0),plane_no=(0,1,0),clear_inner=True)
            es=[x for x in res['geom_cut'] if isinstance(x,bmesh.types.BMEdge) and x.is_valid and x.is_boundary]
            if es:bmesh.ops.holes_fill(bm,edges=es,sides=0)
            bm.to_mesh(m);bm.free();m.update()
        if not m.polygons:continue
        ob=bpy.data.objects.new('剖段 / '+l,m);unit.objects.link(ob)
        if bevel:
            mod=ob.modifiers.new('断面倒角','BEVEL');mod.width=.06;mod.segments=2;mod.harden_normals=True
    groups.clear()
    s.camera=camera(s,'E ｜省水池横剖',(337,148,140),(0,86,37),201)
    annotate(s)
    return s
def main():
    out=root/('references/核验/调试' if '--staging' in sys.argv else 'output')
    if (out/'Madao.blend').exists() and '--replace-model' not in sys.argv:
        raise FileExistsError('Madao.blend exists. Back up edits and pass -- --replace-model to regenerate.')
    for o in list(bpy.data.objects):bpy.data.objects.remove(o,do_unlink=True)
    for c in list(bpy.data.collections):bpy.data.collections.remove(c)
    scene.name='01 ｜马道枢纽'
    settings(scene)
    daylight(scene)
    finish_surfaces()
    scene['地形']='Copernicus GLO-30 + OSM 局部配准，边坡与村庄为近似。详见说明。'
    scene['光照与纹理']='Poly Haven CC0 实采天空、混凝土与草地。环境光并非本地实测。来源见 references/实拍与材质.md'
    scene['图纸']='董霞等，马道枢纽平面布置，2025，图 1–3、8。独立展示复原，非竣工测量。'
    scene['局部坐标']='X 指向下游，Y 指向左岸，Z 为设计高程。1 单位 = 1 m'
    scene['示意水位']='上游 62.10 / 一线 59.40 / 二线 38.20 / 下游 35.00 m'
    print('Generating chamber and machinery',flush=True)
    section_body();ends();machines()
    gantry(-196,2,66.8,'上闸首');gantry(190,0,66.8,'下闸首')
    build_bridge();channels();spill()
    extras();apron_details()
    mooring(-464,-76.88,UP,1);mooring(-520,76.88,UP,-1)
    mooring(608,76.88,DN,-1)
    mooring(550,-76.88,DN,1);mooring(657,-76.88,DN,1)
    mooring(-613,76.88,UP,-1)
    signs();add_markers()
    flush()
    print('Generating hills',flush=True)
    terrain();distant_bridge()
    from eco import wildlife
    wildlife();flush()
    ship=build_vessel();ship.location=(21,37,LEVEL[1]);ship.rotation_euler.z=-pi/2
    for o in [ship,*list(ship.children_recursive)]:move(o,'09 内河集装箱船 · 比例参照')
    print('Cameras and section',flush=True)
    scene.camera=camera(scene,'A ｜枢纽全景',(688,-715,732),(33,39,52),0,48.5)
    camera(scene,'B ｜下游望上游',(786,-104,339),(-40,19,43),0,39.25)
    camera(scene,'C ｜门叶与背拉杆',(-114,-31,62.7),(-165,-37,56.4),0,42)
    camera(scene,'D ｜省水池阀站',(156,159,114),(12,98,61),0,37)
    photo=json.loads((root/'references'/'shot.json').read_text(encoding='utf8'))
    camera(scene,'F ｜通航后航拍对照',photo['eye'],photo['aim'],0,photo['lens36'])
    camera(scene,'G ｜总平面',(9,12,1350),(9,12,50),870)
    camera(scene,'H ｜闸室、门机和船舶',(233,145,229),(54,13,61),0,48)
    camera(scene,'I ｜上游入口',(-707,-145,428),(-74,2,62),0,46.4)
    camera(scene,'J ｜下游正望交通桥',(587,27,182),(20,16,120),0,20.6)
    camera(scene,'K ｜池侧检修平台',(111,-93,58.0),(55,-94,61.5),0,26)
    camera(scene,'L ｜通航后鸟瞰',(645,-120,364),(-63,14,55),0,36)
    camera(scene,'M ｜闸室内部',(-107,-32,44),(130,-38,56),0,27)
    camera(scene,'N ｜船首与阀站',(124,70,95),(2,36.8,63),0,42)
    camera(scene,'Q ｜人字门侧视',(-133,-47.5,64),(-167,-35.3,60),0,33)
    camera(scene,'O ｜支沟与泄水闸',(-71,245,114),(-175,186,64),0,52)
    camera(scene,'R ｜闸内远眺旧州桥',(-152,-36,73.7),(153,-39,40),0,38)
    camera(scene,'S ｜上游进闸远望',(-969,-11,179),(-104,2,44),0,25)
    camera(scene,'T ｜近看系船柱',(-40,-26,43.5),(-33,-20,40.5),0,42)
    camera(scene,'U ｜上游俯看闸首与消波柱',(-659,4,265),(-156,3,64),0,38)
    camera(scene,'V ｜观测台方向看泄水闸',(-363,353,186),(-171,143,63),0,42)
    from mathutils import Quaternion
    photo=json.loads((root/'references'/'bridge_shot.json').read_text('utf8'))
    w=camera(scene,'W ｜桥下汇流区 · 实拍竖幅',photo['eye'],photo['aim'],0,photo['lens36'])
    w.rotation_euler=((Vector(photo['aim'])-Vector(photo['eye'])).to_track_quat('-Z','Y') @ Quaternion((0,0,1),photo['roll_rad'])).to_euler()
    w['输出画幅']='3:4，建议 1620 × 2160'
    camera(scene,'X ｜跌水侧墙与分隔岛',(552,216,110),(269,130,45),0,37)
    def matched(name,eye,aim,mm,roll,aspect):
        c=camera(scene,name,eye,aim,0,mm)
        c.rotation_euler=((Vector(aim)-Vector(eye)).to_track_quat('-Z','Y') @ Quaternion((0,0,1),roll)).to_euler()
        c['输出画幅']=aspect
        return c
    matched('W2 ｜观景坡横看汇流区与村口',(666.027,197.331,83.436),(179.146,133.061,-10.463),24.522,.023563,'4:3')
    matched('Y ｜桥中线看下游辅导航墙',(215.21,5.72,70.66),(679.144,.756,-115.729),26.0625,-.003,'3:4')
    matched('Y2 ｜桥侧看泊位和旧州桥',(215.22,134.22,70.72),(699.781,19.331,25.987),88.447,-.014,'3:4')
    matched('Y3 ｜桥上斜看分隔岛尖和导航墙',(215.219,77.951,70.49),(714.981,63.464,65.237),22.903,-.042116,'4:3')
    from lookout import O as stairfoot,A as stairaxis,B as stairside
    matched('W3 ｜临水路看踏步与排水槽',stairfoot-stairaxis*5.87+stairside*.299+Vector((0,0,1.57)),
             stairfoot+stairaxis*15.45+stairside*.593+Vector((0,0,9.57)),26.22,.0044,'3:4')
    matched('X3 ｜侧看跌水高墙与低墙的转折',(217.117,275.794,71.222),(607.228,-35.636,99.946),25.174,-.00447,'4:3')
    matched('D4 ｜右岸俯看省水池与柱列',(92.691,-288.297,107.46),(-17.949,199.298,85.46),24.055,-.010369,'4:3')
    matched('X2 ｜桥头看跌水侧墙和弯岸',(216.762,258.8,70.95),(670.867,74.307,-27.797),38.973,-.0096,'3:4')
    matched('Z ｜桥上空俯看两岸导墙与闸室',(455.276,-29.383,214.967),(-5.267,16.798,25.843),37.373,.01118,'16:9')
    matched('B2 ｜交通桥上看闸区与门架',(214.13,104.45,70.89),(188.63,33.43,73.57),31.21,-.004,'3:4')
    matched('O2 ｜坝顶看泄水闸门机',(-200.027,229.31,76.48),(-192.4,201.25,77.04),29.48,.008,'3:4')
    matched('O3 ｜左岸辅路看中间渠道',(-101.15,217.94,74.29),(374.61,64.85,68.38),44.59,-.003,'3:4')
    matched('O4 ｜泄水闸三孔出口立面',(-125.283,217.698,74.792),(-555.376,-14.917,-29.659),19.896,-.01768,'3:4')
    matched('D3 ｜池侧阀站与上闸首梁面',(128.129,225.096,75.971),(-257.01,-92.847,51.877),64.083,-.01385,'3:4')
    matched('D2 ｜上闸首池侧架空廊',(-101.472,217.91,74.05),(-284.25,-243.1,37.775),51.08,.005,'3:4')
    from valley import ecology_xy
    camera(scene,'V2 ｜上游运河生态廊桥',(*ecology_xy(-50.48,-167),68.75),(*ecology_xy(-20,0),83.54),0,22.1)
    section()
    exploded(scene,settings,camera)
    bpy.context.window.scene=scene
    from canal_water import apply as shade_water
    shade_water(scene)
    for o in scene.objects:o.select_set(False)
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            a=area.spaces.active;a.clip_start=.1;a.clip_end=13500
            a.overlay.show_overlays=False;a.shading.color_type='MATERIAL'
            a.shading.light='STUDIO';a.shading.studio_light='paint.sl'
            a.shading.show_cavity=True;a.shading.cavity_type='WORLD'
            a.region_3d.view_distance=735;a.region_3d.view_location=(0,0,50)
            a.region_3d.view_rotation=scene.camera.rotation_euler.to_quaternion()
            a.region_3d.view_perspective='CAMERA';a.region_3d.view_camera_zoom=1
    bpy.context.view_layer.update()
    # The camera view is the initial Blender composition. Model stays in metres.
    for mat_ in list(bpy.data.materials):
        if not mat_.users:bpy.data.materials.remove(mat_)
    for font in list(bpy.data.fonts):
        if not font.users and font.filepath and font.filepath!='<builtin>':bpy.data.fonts.remove(font)
    out.mkdir(parents=True,exist_ok=True)
    read=bpy.data.texts.new('使用说明 ｜ READ ME')
    read.write('马道枢纽 | 设计资料和通航影像复原，展示用途。\n01 主场景，02 是独立的左岸短剖段，03 是闸底出水孔分解图。模型坐标和取值见场景自定义属性。\n从项目启动器打开后，在三维视图的“核对视角”菜单切换 40 个机位和画幅。W 为原照视角，X2 与 X3 为反看，A 回到全景。\n直接打开工程，可在大纲视图中选择相机后按 Ctrl + 小键盘 0 切换，按小键盘 0 进出相机。\n按 Home 查看全部，选中部件后按小键盘 . 聚焦。\n分层部件可单独隐藏。本机 GPU 预览已启用。点击枢纽全景可恢复全部集合与 A 相机。\n水面按五类水域设置。选水面后在着色器编辑器调整「受风程度」「波纹强度」「静水粗糙度」。\n')
    print('main meshes:',sum(o.type=='MESH' for o in scene.objects),'components:',len(bpy.data.collections),flush=True)
    if '--static-only' not in sys.argv:
        from build_passage import attach
        attach()
        if '--passage-only' not in sys.argv:
            from build_cycle import engineering, exterior, patch
            win=bpy.context.window
            first=win.scene
            engineering()
            patch(exterior())
            from build_cinema import attach_cinema
            attach_cinema(with_sound='--mute' not in sys.argv)
            win.scene=first
            read.write('\n05 地下输水与双向过闸，06 双向通航外景，按菜单选择机位。\n')
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'Madao.blend'),compress=True,relative_remap=False)
if __name__=='__main__':main()
