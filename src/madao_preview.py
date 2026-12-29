"""Local Blender 4.5 viewport helper. No code is loaded from the open .blend."""
bl_info = {
    "name": "Madao | 马道枢纽视角、光影与通航",
    "author": "Madao project",
    "version": (2, 0, 0),
    "blender": (4, 5, 0),
    "location": "3D View > 核对视角 / 静态光影 / N > 马道",
    "description": "为马道枢纽主工程提供预设视角、光影、地下输水及双向通航控制",
    "category": "3D View",
}
import bpy
import os
from bpy.app.handlers import persistent

TARGET = os.path.normcase(os.path.normpath(os.path.join(
    os.path.dirname(os.path.abspath(__file__)), os.pardir, 'output', 'Madao.blend')))
_attempts = 0


def is_target():
    if __package__:
        return (bool(bpy.data.filepath)
                and os.path.basename(bpy.data.filepath).casefold() == 'madao.blend'
                and any(s.name.startswith('01 ') and '马道枢纽' in s.name for s in bpy.data.scenes))
    return bool(bpy.data.filepath) and os.path.normcase(os.path.normpath(bpy.data.filepath)) == TARGET


def configure_scene(scene):
    # Applied at file setup. Leave resolution, compositing and final sampling intact.
    scene.render.engine = 'CYCLES'
    cyc = scene.cycles
    cyc.device = 'GPU'
    cyc.preview_samples = 32
    cyc.use_preview_adaptive_sampling = True
    cyc.preview_adaptive_threshold = 0.045
    cyc.use_preview_denoising = True
    cyc.preview_denoiser = 'AUTO'
    cyc.preview_denoising_input_passes = 'RGB_ALBEDO_NORMAL'
    cyc.preview_denoising_start_sample = 1
    cyc.preview_denoising_use_gpu = True


def shade(area):
    space = area.spaces.active
    space.shading.use_scene_lights_render = True
    space.shading.use_scene_world_render = True
    space.shading.type = 'RENDERED'
    area.tag_redraw()


def show_all(window):
    layer = window.view_layer
    def walk(parent):
        for branch in parent.children:
            if branch.collection.hide_viewport:
                branch.collection.hide_viewport = False
            if branch.exclude:
                branch.exclude = False
            if branch.hide_viewport:
                branch.hide_viewport = False
            walk(branch)
    walk(layer.layer_collection)
    layer.update()
    for obj in layer.objects:
        if obj.hide_viewport:
            obj.hide_viewport = False
        if obj.hide_get(view_layer=layer):
            obj.hide_set(False, view_layer=layer)
    layer.update()


def restore(window, area):
    context = bpy.context
    if window.screen.is_animation_playing:
        bpy.ops.screen.animation_cancel(restore_frame=False)
    scene = next((s for s in bpy.data.scenes if s.name.startswith("01 ") and "马道枢纽" in s.name), None)
    if not scene:
        return False
    camera = next((o for o in scene.objects if o.type == 'CAMERA' and o.name.startswith("A ")), None)
    if not camera:
        return False
    space = area.spaces.active
    if space.local_view:
        region = next(r for r in area.regions if r.type == 'WINDOW')
        with context.temp_override(window=window, area=area, region=region):
            bpy.ops.view3d.localview(frame_selected=False)
    if window.scene != scene:
        window.scene = scene
    space.use_local_collections = False
    show_all(window)
    scene.camera = camera
    space.camera = camera
    space.lock_camera = False
    space.clip_start = .1
    space.clip_end = 13500
    if __package__:
        from . import view_config, static_looks
        view_config.apply(scene, camera, 'A')
        static_looks.camera_mist(scene, 'A')
    space.overlay.show_overlays = False
    reg = space.region_3d
    reg.view_location = (0, 0, 50)
    reg.view_distance = 735
    reg.view_rotation = camera.rotation_euler.to_quaternion()
    reg.view_camera_zoom = 1
    reg.view_camera_offset = (0, 0)
    reg.view_perspective = 'CAMERA'
    shade(area)
    return True


def preview():
    global _attempts
    if bpy.app.background or not is_target():
        return None
    ready = False
    for window in bpy.context.window_manager.windows:
        if not window.screen:
            continue
        views = [a for a in window.screen.areas if a.type == 'VIEW_3D']
        if not views:
            continue
        area = max(views, key=lambda a: a.width*a.height)
        # Recover only the ship-only shortcut state. Keep intentional edits and other partial views.
        layer = window.view_layer.layer_collection
        displayed = [b for b in layer.children if b.is_visible]
        if (window.scene.name.startswith('01 ') and len(displayed) == 1
                and displayed[0].name.startswith('09 ') and len(layer.children) > 1):
            restore(window, area)
        else:
            shade(area)
        ready = True
    if not ready and _attempts < 20:
        _attempts += 1
        return .25
    return None


@persistent
def file_opened(_):
    global _attempts
    if bpy.app.background or not is_target():
        return
    _attempts = 0
    if not bpy.app.timers.is_registered(preview):
        bpy.app.timers.register(preview, first_interval=.2)


class VIEW3D_OT_madao_overview(bpy.types.Operator):
    bl_idname = "view3d.madao_overview"
    bl_label = "枢纽全景"
    bl_description = "显示马道枢纽全部集合，退出局部视图，回到 A 相机和渲染预览"
    bl_options = {'UNDO'}

    @classmethod
    def poll(cls, context):
        return (is_target() and context.area and context.area.type == 'VIEW_3D'
                and context.mode == 'OBJECT')

    def execute(self, context):
        if not restore(context.window, context.area):
            self.report({'WARNING'}, "没有找到马道枢纽全景相机")
            return {'CANCELLED'}
        return {'FINISHED'}


def draw_overview(self, context):
    if is_target() and context.area and context.area.type == 'VIEW_3D':
        self.layout.operator("view3d.madao_overview", text="枢纽全景", icon='OUTLINER_OB_CAMERA')


def register():
    bpy.utils.register_class(VIEW3D_OT_madao_overview)
    bpy.types.VIEW3D_MT_editor_menus.append(draw_overview)
    bpy.app.handlers.load_post.append(file_opened)
    # Registration can run before any file is accessible. Poll the active path at draw time.
    if __package__:
        from . import views
        try:
            views.register_ui()
        except Exception:
            bpy.app.handlers.load_post.remove(file_opened)
            bpy.types.VIEW3D_MT_editor_menus.remove(draw_overview)
            bpy.utils.unregister_class(VIEW3D_OT_madao_overview)
            raise


def unregister():
    if __package__:
        from . import views
        views.unregister_ui()
    if bpy.app.timers.is_registered(preview):
        bpy.app.timers.unregister(preview)
    if file_opened in bpy.app.handlers.load_post:
        bpy.app.handlers.load_post.remove(file_opened)
    bpy.types.VIEW3D_MT_editor_menus.remove(draw_overview)
    bpy.utils.unregister_class(VIEW3D_OT_madao_overview)
