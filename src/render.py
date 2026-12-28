"""Example: blender --factory-startup --background -P src/render.py -- ABE 2160 32"""
import bpy, os, sys, time, math
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'src'))
from view_config import CODES,lookup,apply
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
views=args[0] if args else 'FABCDEG'
if views.upper()=='ALL':views=CODES
elif ',' in views or any(c.isdigit() for c in views):views=[q for q in views.split(',') if q]
width=int(args[1]) if len(args)>1 else 2160
spp=int(args[2]) if len(args)>2 else 64
dest=root/('references/核验/调试' if '--staging' in args else 'output')
out=root/'references/核验/试渲染' if width<1600 else dest
out.mkdir(exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(dest/'Madao.blend'))
gpu=False
pref=bpy.context.preferences.addons['cycles'].preferences
for name in ([] if '--cpu' in args else ['OPTIX','CUDA','HIP','METAL']):
    try:
        pref.compute_device_type=name
        pref.get_devices()
        for d in pref.devices:
            d.use=d.type==name
            if d.use:gpu=True;print('Rendering with',d.name,name,flush=True)
        if gpu: break
    except (TypeError,RuntimeError):continue
for v in views:
    sc,cam=lookup(bpy.data.scenes,v)
    bpy.context.window.scene=sc
    apply(sc,cam,v,width)
    sc.render.use_persistent_data=True
    sc.cycles.samples=spp;sc.cycles.use_denoising=True
    sc.cycles.device='GPU' if gpu else 'CPU'
    if not gpu:sc.render.threads_mode='FIXED';sc.render.threads=10
    sc.render.filepath=str(out/(v+'.png'))
    bpy.ops.render.render(write_still=True,scene=sc.name)
    print('DONE',sc.camera.name,sc.render.filepath,flush=True)

