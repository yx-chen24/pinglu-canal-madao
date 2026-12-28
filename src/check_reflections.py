"""Measure view-dependent reflection energy on the actual rendered water.

Run with Blender in background. Optional --reference path/to/old.blend runs
the same comparison on an unchanged file. No output is saved into either scene.
"""
from pathlib import Path
import argparse
import hashlib
import sys
import json
import tempfile
import bpy
import numpy as np

root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'src'))
import view_config as cfg

parser=argparse.ArgumentParser()
parser.add_argument('--model',type=Path,default=root/'output'/'Madao.blend')
parser.add_argument('--reference',type=Path)
parser.add_argument('--report',type=Path,default=root/'references'/'核验'/'reflections.json')
parser.add_argument('--views',default='F,S,Y3,A,X')
parser.add_argument('--samples',type=int,default=32)
parser.add_argument('--width',type=int,default=1200)
args=parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
args.report=args.report.resolve()
args.model=args.model.resolve()
if args.reference:args.reference=args.reference.resolve()
views=args.views.split(',')
boxes={
    'upper_channel':(-730,-375,-54,54,62.1),
    'lower_channel':(375,730,-54,54,35.),
    'lower_pier':(324,540,91,178,35.),
    'island':(301,344,117,192,35.),
    'upper_centre':(-585,-505,-33,33,62.1),
    'lower_centre':(475,545,-33,33,35.),
    'bend_upstream':(-1040,-755,-66,58,62.1),
    'bend_downstream':(758,1100,-64,64,35.)
}

def passes(scene,directory):
    vl=scene.view_layers[0]
    vl.use_pass_position=True
    vl.use_pass_material_index=True
    vl.use_pass_glossy_direct=True
    vl.use_pass_glossy_indirect=True
    vl.use_pass_glossy_color=True
    scene.use_nodes=True
    tree=scene.node_tree
    tree.nodes.clear()
    layer=tree.nodes.new('CompositorNodeRLayers')
    layer.scene=scene
    print('LAYERS',[(q.name,q.enabled) for q in layer.outputs if q.enabled],flush=True)
    def combine(a,b,op):
        n=tree.nodes.new('CompositorNodeMixRGB')
        n.blend_type=op
        n.inputs[0].default_value=1.
        tree.links.new(a,n.inputs[1]);tree.links.new(b,n.inputs[2])
        return n.outputs[0]
    n=tree.nodes.new('CompositorNodeOutputFile')
    n.base_path=str(directory)
    n.format.file_format='OPEN_EXR'
    n.format.color_depth='32'
    n.format.color_mode='RGB'
    n.file_slots.clear()
    p=layer.outputs
    light=combine(p['GlossDir'],p['GlossInd'],'ADD')
    glossy=combine(light,p['GlossCol'],'MULTIPLY')
    for name,socket in (('all',p['Image']),('gloss',glossy),('world',p['Position']),('water',p['IndexMA'])):
        n.file_slots.new(name)
        tree.links.new(socket,n.inputs[-1])
    out=tree.nodes.new('CompositorNodeComposite')
    tree.links.new(p['Image'],out.inputs[0])

def read_pass(folder,key):
    path=next(folder.glob(key+'*.exr'))
    im=bpy.data.images.load(str(path),check_existing=False)
    try:
        w,h=im.size
        a=np.empty((h,w,4),np.float32)
        im.pixels.foreach_get(a.reshape(-1))
        return a[:,:,:3].copy()
    finally:bpy.data.images.remove(im)

def stats(folder):
    def luma(key):
        a=read_pass(folder,key)
        return .2126*a[:,:,0]+.7152*a[:,:,1]+.0722*a[:,:,2]
    y=luma('all')
    g=luma('gloss')
    channel=read_pass(folder,'water')[:,:,0]
    water=np.abs(channel-73.)<.1
    # Reject silhouette pixels. Gloss and Beauty are filtered, ID and Position
    # use a single hit. Include only samples with eight neighbouring water hits.
    clear=water.copy()
    for i in range(-1,2):
        for j in range(-1,2):
            clear&=np.roll(water,(i,j),axis=(0,1))
    x,r,z=read_pass(folder,'world').transpose(2,0,1)
    res={}
    for key,(x0,x1,r0,r1,h) in boxes.items():
        mask=clear&(x>x0)&(x<x1)&(r>r0)&(r<r1)&(np.abs(z-h)<.08)
        count=int(mask.sum())
        if count<75:continue
        light=g[mask].astype('d')
        total=y[mask].astype('d')
        assert np.isfinite(light).all() and total.mean()>0 and light.mean()>0
        res[key]=dict(water_pixels=count,mean_Y=round(float(total.mean()),6),
                      glossy_Y=round(float(light.mean()),6),
                      glossy_fraction=round(float(light.sum()/total.sum()),5))
    if not res:print('NO HITS',water.sum(),x[water][:6],r[water][:6],z[water][:6],flush=True)
    assert res
    return res

def measure(path):
    path=path.resolve()
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
    prefs=bpy.context.preferences.addons['cycles'].preferences
    gpu=False
    for name in ['OPTIX','CUDA','HIP','METAL','ONEAPI']:
        try:
            prefs.compute_device_type=name;prefs.get_devices()
            for d in prefs.devices:
                d.use=d.type==name
                if d.use:gpu=True
            if gpu:break
        except (TypeError,RuntimeError):continue
    bpy.data.materials['引航道 · 江绿'].pass_index=73
    report={'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'views':{}}
    with tempfile.TemporaryDirectory(dir=args.report.parent,prefix='pass_') as tmp:
        for code in views:
            scene,camera=cfg.lookup(bpy.data.scenes,code)
            bpy.context.window.scene=scene
            cfg.apply(scene,camera,code,args.width)
            scene.render.engine='CYCLES'
            scene.cycles.device='GPU' if gpu else 'CPU'
            scene.cycles.use_denoising=False
            scene.cycles.use_adaptive_sampling=False
            scene.cycles.samples=args.samples
            scene.render.use_persistent_data=True
            folder=Path(tmp)/code
            folder.mkdir()
            passes(scene,folder)
            scene.render.use_compositing=True
            bpy.ops.render.render(scene=scene.name)
            result=stats(folder)
            print('PASS',code,[(k,v['water_pixels'],v['glossy_fraction']) for k,v in result.items()],flush=True)
            report['views'][code]=result
    return report

args.report.parent.mkdir(parents=True,exist_ok=True)
result={'method':'在指定世界坐标范围内筛选引航道材质平面，剔除边缘像素。以合成雾、降噪和显示变换前的 Cycles 线性亮度计，反射份额为 sum(Y((GlossDir + GlossInd) × GlossCol)) / sum(Y(Combined))。数值为本模型特定天气与机位的渲染结果，不能解释为现场测量或水的固有反射率。',
        'samples_per_pixel':args.samples,'long_side_px':args.width,
        'bounds_m_x_min_max_y_min_max_z':boxes,
        'model':measure(args.model)}
if args.reference:result['before']=measure(args.reference)
args.report.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
