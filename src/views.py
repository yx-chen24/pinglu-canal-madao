"""Madao controls for the installed add-on and the standalone launcher."""
import bpy
from pathlib import Path
import runpy
import os
import sys

if __package__:
    # The installed add-on uses only its own packaged modules, never an open file's scripts.
    from . import view_config, static_looks
    preview = vars(sys.modules[__package__])
    TARGET = preview['TARGET']
    config = vars(view_config)
    static = vars(static_looks)
else:
    BASE = Path(__file__).resolve().parent
    TARGET = os.path.normcase(os.path.normpath(str(BASE.parent / 'output' / 'Madao.blend')))
    config = runpy.run_path(str(BASE / 'view_config.py'))
    preview = runpy.run_path(str(BASE / 'madao_preview.py'))
    static=runpy.run_path(str(BASE/'static_looks.py')) if (BASE/'static_looks.py').exists() else None

def our_file():
    if __package__:
        return preview['is_target']()
    return bpy.data.filepath and os.path.normcase(os.path.normpath(bpy.data.filepath)) == TARGET

def go(context, code, start=1, rendered=False, detail=''):
    window = context.window
    area = context.area
    if not area or area.type != 'VIEW_3D':
        area = max((a for a in window.screen.areas if a.type == 'VIEW_3D'),
                   key=lambda a:a.width*a.height, default=None)
    if not area:
        raise ValueError('请在三维视图中使用核对视角。')
    transit = code in ('04','05','06')
    if transit:
        scene = next(s for s in bpy.data.scenes if s.name.startswith(code+' '))
        camera = scene.camera
        if code=='06' and '时段' in scene:
            if detail=='@':
                camera=scene.camera
            elif detail:
                camera=next(o for o in scene.objects if o.type=='CAMERA' and o.get('特写')==detail)
            else:
                camera=next(o for o in scene.objects if o.type=='CAMERA' and o.get('分镜主相机'))
            scene.camera=camera
    else:
        scene, camera = config['lookup'](bpy.data.scenes, code)
    if context.screen.is_animation_playing:
        bpy.ops.screen.animation_cancel(restore_frame=False)
    space = area.spaces.active
    if space.local_view:
        region = next(r for r in area.regions if r.type == 'WINDOW')
        with context.temp_override(window=window, area=area, region=region):
            bpy.ops.view3d.localview(frame_selected=False)
    if transit and not rendered:
        space.shading.type = 'SOLID'
    if window.scene != scene:
        window.scene = scene
    space = area.spaces.active
    space.use_local_collections = False
    if transit:
        # Panel visibility is keyed. Never call show_all on the animated scene.
        scene.frame_set(start)
    else:
        preview['show_all'](window)
        config['apply'](scene, camera, code)
        if static:static['camera_mist'](scene,code)
    space.lock_camera = False
    space.camera = camera
    space.clip_start = .1
    space.clip_end = 13500
    space.overlay.show_overlays = False
    rv = space.region_3d
    rv.view_camera_offset = (0,0)
    # Fit the full camera gate to the available area, including portraits.
    aspect = scene.render.resolution_x / scene.render.resolution_y
    region = next(r for r in area.regions if r.type=='WINDOW')
    width = max(1, region.width)
    height = max(1, region.height)
    long_side = min(width, height*aspect) * max(1.,1/aspect)
    rv.view_camera_zoom = max(-28,min(26,50*((4*.90*long_side/max(width,height))**.5-2**.5)))
    rv.view_rotation = (camera.matrix_world.to_quaternion() if transit
                        else camera.rotation_euler.to_quaternion())
    rv.view_perspective = 'CAMERA'
    if transit and not rendered:
        space.shading.type = 'SOLID'
        space.shading.color_type = 'MATERIAL'
        space.shading.light = 'STUDIO'
        if code=='05':
            space.shading.background_type='WORLD'
            space.shading.show_cavity=True
            space.shading.cavity_type='BOTH'
            space.shading.show_object_outline=False
        else:
            space.shading.background_type='THEME'
            space.shading.show_cavity=False
            space.shading.show_object_outline=True
        area.tag_redraw()
    else:
        preview['shade'](area)
    window.view_layer.update()


class VIEW3D_OT_madao_passage(bpy.types.Operator):
    bl_idname = 'view3d.madao_passage'
    bl_label = '过闸演示'
    bl_description = '切换到通航场景中的对应机位。F12 渲染当前帧，分镜模式下按空格播放或暂停'
    target: bpy.props.StringProperty(name='场景',default='04')
    detail: bpy.props.StringProperty(name='特写',default='')
    start: bpy.props.IntProperty(name='起始帧', default=1, min=1, max=6750)
    rendered: bpy.props.BoolProperty(name='写实渲染', default=False)

    @classmethod
    def poll(cls, context):
        return bool(our_file() and context.mode == 'OBJECT' and context.window
                    and any(s.name.startswith('04 ') for s in bpy.data.scenes))

    def execute(self, context):
        try:
            go(context, self.target, self.start, self.rendered, self.detail)
        except (StopIteration, ValueError, RuntimeError) as e:
            self.report({'WARNING'}, str(e) or '请检查一线下行场景与相机')
            return {'CANCELLED'}
        return {'FINISHED'}


def has_static():
    return static is not None and any(s.name.startswith('06 ') and '时段' in s for s in bpy.data.scenes)

def apply_static(context,look):
    sc=next(s for s in bpy.data.scenes if s.name.startswith('01 '))
    area=context.area
    if not area or area.type!='VIEW_3D':
        area=max((a for a in context.window.screen.areas if a.type=='VIEW_3D'),key=lambda a:a.width*a.height)
    if context.window.scene!=sc:
        code=sc.camera.name.split(' ')[0] if sc.camera else 'A'
        go(context,code if code in config['CODES'] else 'A')
    elif context.screen.is_animation_playing:
        bpy.ops.screen.animation_cancel(restore_frame=False)
    static['apply'](sc,look)
    if look=='原日光' and sc.camera:
        code=sc.camera.name.split(' ')[0]
        if code in config['CODES']:sc.world.mist_settings.start=config['MIST'].get(code,33)
    space=area.spaces.active
    space.overlay.show_overlays=False
    preview['shade'](area)
    context.window.view_layer.update()
    area.tag_redraw()

class VIEW3D_OT_madao_static(bpy.types.Operator):
    bl_idname='view3d.madao_static'
    bl_label='01 静态光影'
    bl_description='在 01 的静态船位下切换光照及岸边细节。按 F12 查看雾和灯光柔晕'
    bl_options={'UNDO'}
    look:bpy.props.StringProperty(name='光照',default='晴昼')
    @classmethod
    def poll(cls,context):
        return our_file() and context.mode=='OBJECT' and has_static()
    def execute(self,context):
        try:
            apply_static(context,self.look)
        except (KeyError,ValueError,RuntimeError,StopIteration,AttributeError) as e:
            self.report({'ERROR'},'静态光影切换失败 '+str(e))
            return {'CANCELLED'}
        return {'FINISHED'}

def static_buttons(layout,context,vertical=False):
    if not has_static():return
    current=context.scene.get(static['KEY'],{}).get('look','原日光') if context.scene.name.startswith('01 ') else ''
    if not vertical:layout.label(text='01 静态光影  ·  保持原船位')
    row=layout.column(align=True) if vertical else layout.row(align=True)
    for label in ('晨雾','晴昼','夕照','夜景','原日光'):
        active=label==current
        row.operator('view3d.madao_static',text=label,icon='CHECKMARK' if active and vertical else 'NONE',depress=active).look=label
    layout.separator()

class VIEW3D_MT_madao_static(bpy.types.Menu):
    bl_idname='VIEW3D_MT_madao_static'
    bl_label='静态光影'
    @classmethod
    def poll(cls, context):
        return bool(our_file() and has_static())

    def draw(self,context):
        static_buttons(self.layout,context,True)
        self.layout.label(text='F12 查看完整效果')

def passage_buttons(layout, context, compact=False):
    static_buttons(layout,context)
    if not any(s.name.startswith('04 ') for s in bpy.data.scenes):
        return
    col=layout.column(align=True)
    scenes={s.name[:2] for s in bpy.data.scenes}
    def jump(container,code,label,start,icon='NONE'):
        op=container.operator('view3d.madao_passage',text=label,icon=icon)
        op.target=code
        op.start=start
        return op
    if '05' in scenes:
        jump(col,'05','地下输水与双向过闸 · 3 分 45 秒',1,'PLAY')
        row=col.row(align=True)
        for title,start in [('蓄水',1126),('回灌',3826),('全貌',5410),('盖板',6080),('阀门',6361)]:
            jump(row,'05',title,start)
        col.separator()
    if '06' in scenes:
        jump(col,'06','双向通航外景 · 3 分钟',1,'PLAY')
        row=col.row(align=True)
        for title,start in [('下行',480),('上行',2701),('横剖',3826),('出闸',4866)]:
            jump(row,'06',title,start)
        if any(s.name.startswith('06 ') and '时段' in s for s in bpy.data.scenes):
            row=col.row(align=True)
            for title,start in [('晨雾',113),('夕照',2300),('夜航',4866)]:
                jump(row,'06',title,start,'SHADING_RENDERED').rendered=True
            row=col.row(align=True)
            for title,start in [('测量组',890),('巡检车',950),('消落带',1634)]:
                op=jump(row,'06',title,start)
                op.detail=title
                op.rendered=True
        if context.scene.name.startswith('06 '):
            op=jump(col,'06','当前帧 · 写实预览',context.scene.frame_current,'SHADING_RENDERED')
            op.detail='@'
            op.rendered=True
            if context.scene.camera and context.scene.camera.get('特写'):
                jump(col,'06','返回分镜相机',context.scene.frame_current,'CAMERA_DATA')
        col.separator()
    col.operator('view3d.madao_passage', text='下行演示 · 90 秒', icon='PLAY')
    row=col.row(align=True)
    for name,start in [('上闸门',295),('省水池',1153),('下闸门',1661),('过桥',2056)]:
        row.operator('view3d.madao_passage',text=name).start=start
    if context.scene.name.startswith('04 '):
        op=col.operator('view3d.madao_passage',text='当前帧 · 写实预览',icon='SHADING_RENDERED')
        op.start=context.scene.frame_current
        op.rendered=True
    if compact:
        col.label(text='空格播放或暂停，F12 渲染单帧')
    layout.separator()


class VIEW3D_OT_madao_shot(bpy.types.Operator):
    bl_idname = 'view3d.madao_shot'
    bl_label = '核对视角'
    bl_description = '切换到预设相机，恢复全部可见集合，并设置相应的渲染画幅。F12 渲染此视角'
    bl_options = {'UNDO'}
    code: bpy.props.StringProperty(name='机位', default='W')

    @classmethod
    def poll(cls, context):
        return bool(our_file() and context.mode == 'OBJECT' and context.window)

    def execute(self, context):
        try:
            go(context, self.code)
        except (StopIteration, ValueError, RuntimeError) as e:
            self.report({'WARNING'}, str(e) or '请检查场景与相机名称')
            return {'CANCELLED'}
        return {'FINISHED'}


def show_group(layout, keys):
    for code in keys:
        try:
            _,cam = config['lookup'](bpy.data.scenes, code)
        except StopIteration:
            continue
        label = cam.name.replace(' ｜','   ').replace('桥上空俯看两岸导墙与闸室','两岸导墙与闸室')
        row = layout.row(align=True)
        current = bpy.context.scene.camera == cam
        row.operator('view3d.madao_shot',text=label,icon='CHECKMARK' if current else 'NONE',
                     depress=current).code=code


class VIEW3D_MT_madao_shots(bpy.types.Menu):
    bl_idname = 'VIEW3D_MT_madao_shots'
    bl_label = '核对视角'

    @classmethod
    def poll(cls, context):
        return bool(our_file())

    def draw(self, context):
        passage_buttons(self.layout, context)
        row = self.layout.row()
        for title,keys in config['GROUPS']:
            column=row.column()
            column.label(text=title,icon='OUTLINER_OB_CAMERA')
            column.separator()
            show_group(column,keys)


class VIEW3D_PT_madao_shots(bpy.types.Panel):
    bl_label = '核对视角'
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = '马道'

    @classmethod
    def poll(cls, context):
        return bool(our_file())

    def draw(self, context):
        layout=self.layout
        if context.mode != 'OBJECT':
            layout.label(text='请先切换到物体模式',icon='INFO')
        passage_buttons(layout, context, True)
        layout.label(text='静态机位切换会恢复画幅与集合')
        layout.label(text='F12 渲染当前相机')
        for title,keys in config['GROUPS']:
            col=layout.box().column(align=True)
            col.label(text=title)
            show_group(col,keys)


def menu(self, context):
    if our_file() and context.area and context.area.type=='VIEW_3D':
        self.layout.menu('VIEW3D_MT_madao_shots', text='核对视角')
        if has_static():self.layout.menu('VIEW3D_MT_madao_static', text='静态光影')


def initial():
    # Keep the saved composition. Only apply the rendered shading.
    if not our_file() or bpy.app.background:
        return None
    for window in bpy.context.window_manager.windows:
        area=max((a for a in window.screen.areas if a.type=='VIEW_3D'),
                 key=lambda a:a.width*a.height,default=None)
        if area:
            preview['shade'](area)
    return None


UI_CLASSES = (
    VIEW3D_OT_madao_static, VIEW3D_MT_madao_static,
    VIEW3D_OT_madao_passage, VIEW3D_OT_madao_shot,
    VIEW3D_MT_madao_shots, VIEW3D_PT_madao_shots,
)


def register_ui():
    registered = []
    try:
        for cls in UI_CLASSES:
            bpy.utils.register_class(cls)
            registered.append(cls)
        bpy.types.VIEW3D_MT_editor_menus.prepend(menu)
    except Exception:
        for cls in reversed(registered):
            bpy.utils.unregister_class(cls)
        raise


def unregister_ui():
    bpy.types.VIEW3D_MT_editor_menus.remove(menu)
    for cls in reversed(UI_CLASSES):
        bpy.utils.unregister_class(cls)


# A launcher on a computer without the package may still load the UI for this session.
if (not __package__ and not bpy.app.background and our_file()
        and not hasattr(bpy.types, 'VIEW3D_MT_madao_shots')):
    register_ui()
    # The earlier local add-on already has a dedicated overview control.
    # Reuse it in this launched process only, so returning to A from portrait
    # views resets the output gate, or from T restores the ordinary exposure.
    local=sys.modules.get('madao_preview')
    if (local and getattr(local,'TARGET',None)==TARGET and hasattr(local,'restore')
            and not getattr(local.restore,'applies_format',False)):
        def restore_overview(window,area,original=local.restore):
            if window.screen.is_animation_playing:
                bpy.ops.screen.animation_cancel(restore_frame=False)
            ok=original(window,area)
            if ok and our_file():
                sc=window.scene
                config['apply'](sc,sc.camera,'A')
                if static:static['camera_mist'](sc,'A')
                area.spaces.active.clip_end=13500.
            return ok
        restore_overview.applies_format=True
        local.restore=restore_overview
    bpy.app.timers.register(initial,first_interval=.5)
