"""Transient UI for this project's explicitly launched Blender process.
No startup changes or automatic execution of scripts embedded in a .blend.
"""
import bpy
from pathlib import Path
import runpy
import os
import sys

BASE = Path(__file__).resolve().parent
TARGET = os.path.normcase(os.path.normpath(str(BASE.parent / 'output' / 'Madao.blend')))
config = runpy.run_path(str(BASE / 'view_config.py'))
preview = runpy.run_path(str(BASE / 'madao_preview.py'))

def our_file():
    return bpy.data.filepath and os.path.normcase(os.path.normpath(bpy.data.filepath)) == TARGET

def go(context, code, start=1, rendered=False):
    window = context.window
    area = context.area
    if not area or area.type != 'VIEW_3D':
        area = max((a for a in window.screen.areas if a.type == 'VIEW_3D'),
                   key=lambda a:a.width*a.height, default=None)
    if not area:
        raise ValueError('请在三维视图中使用核对视角。')
    transit = code == '04'
    if transit:
        scene = next(s for s in bpy.data.scenes if s.name.startswith('04 '))
        camera = scene.camera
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
        area.tag_redraw()
    else:
        preview['shade'](area)
    window.view_layer.update()


class VIEW3D_OT_madao_passage(bpy.types.Operator):
    bl_idname = 'view3d.madao_passage'
    bl_label = '过闸演示'
    bl_description = '切到一线下行的分镜相机。按空格播放或暂停，拖动时间轴定位，F12 渲染当前帧'
    start: bpy.props.IntProperty(name='起始帧', default=1, min=1, max=2700)
    rendered: bpy.props.BoolProperty(name='写实渲染', default=False)

    @classmethod
    def poll(cls, context):
        return bool(our_file() and context.mode == 'OBJECT' and context.window
                    and any(s.name.startswith('04 ') for s in bpy.data.scenes))

    def execute(self, context):
        try:
            go(context, '04', self.start, self.rendered)
        except (StopIteration, ValueError, RuntimeError) as e:
            self.report({'WARNING'}, str(e) or '请检查一线下行场景与相机')
            return {'CANCELLED'}
        return {'FINISHED'}


def passage_buttons(layout, context, compact=False):
    if not any(s.name.startswith('04 ') for s in bpy.data.scenes):
        return
    col=layout.column(align=True)
    col.operator('view3d.madao_passage', text='过闸演示 · 90 秒', icon='PLAY')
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


if our_file() and not bpy.app.background:
    for cls in [VIEW3D_OT_madao_passage,VIEW3D_OT_madao_shot,VIEW3D_MT_madao_shots,VIEW3D_PT_madao_shots]:
        bpy.utils.register_class(cls)
    bpy.types.VIEW3D_MT_editor_menus.prepend(menu)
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
                area.spaces.active.clip_end=13500.
            return ok
        restore_overview.applies_format=True
        local.restore=restore_overview
    bpy.app.timers.register(initial,first_interval=.5)

