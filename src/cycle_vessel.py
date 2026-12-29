"""Extract the project vessel for the engineering section without changing the .blend.
Run blender --background output/Madao.blend --python-exit-code 1 --python src/cycle_vessel.py
The archive stores per-triangle sRGB paint, not lighting. +X is the bow, Z=0 is the waterline.
"""
from pathlib import Path
import re
import numpy as np


# Hull, primer, deck and boxes distinguish the two sailings. Lamps and safety gear retain their colours.
PAINT_UP = {'船壳':'10504D','防污漆':'9B3E25','防滑甲板':'596760','面漆':'F5EACB','机房':'CCD8C6'}
BOX_UP = ['CF892A','096965','E8D5AA','AD633B','E4AC43','205C64',
             '3B8076','839297','AC643A','5E7163','E0D2B8','11766B']


def up_rgb(name, rgb):
    """Return the upbound sRGB 8-bit paint for a Blender vessel material name."""
    key = name.split('|')[-1].strip().split('.')[0]
    match = re.fullmatch(r'箱(顶)? (\d{2})', key)
    if match:
        color = bytes.fromhex(BOX_UP[int(match[2])])
        return tuple(min(255, c + (16 if match[1] else 0)) for c in color)
    if key in PAINT_UP:
        return tuple(bytes.fromhex(PAINT_UP[key]))
    return tuple(rgb)


def srgb(material):
    linear = np.array(material.diffuse_color[:3]).clip(0., 1.)
    return np.round(np.where(linear <= .0031308, linear * 12.92,
                             1.055 * linear ** (1. / 2.4) - .055) * 255.).astype(np.uint8)


def extract():
    import bpy
    context = bpy.context
    scene = next(s for s in bpy.data.scenes if s.name.startswith('04 '))
    context.window.scene = scene
    scene.frame_set(1051)
    graph = context.evaluated_depsgraph_get()
    root, = [o for o in scene.objects if o.get('passage_ship')]
    origin = np.array(root.evaluated_get(graph).matrix_world.translation)
    vertices, faces, colors, palettes = [], [], [], []
    offset = 0
    children = sorted([ob for ob in root.children_recursive if ob.type == 'MESH'], key=lambda ob:ob.name)
    for src in children:
        ob = src.evaluated_get(graph)
        mesh = ob.data
        mesh.calc_loop_triangles()
        v = np.empty((len(mesh.vertices), 3), dtype=np.float32)
        mesh.vertices.foreach_get('co', v.ravel())
        mat = np.array(ob.matrix_world)
        v = v @ mat[:3, :3].T + (mat[:3, 3] - origin)
        v = v.astype(np.float32)
        tri = np.empty((len(mesh.loop_triangles), 3), dtype=np.int32)
        mesh.loop_triangles.foreach_get('vertices', tri.ravel())
        idx = np.empty(len(tri), dtype=np.int32)
        mesh.loop_triangles.foreach_get('material_index', idx)
        paints = [slot.material for slot in ob.material_slots]
        base = np.array([srgb(p) for p in paints], dtype=np.uint8)
        up = np.array([up_rgb(p.name, c) for p, c in zip(paints, base)], dtype=np.uint8)
        vertices.append(v)
        faces.append(tri + offset)
        colors.append(base[idx])
        palettes.append(up[idx])
        offset += len(v)
    v, f, c, up = map(np.concatenate, (vertices, faces, colors, palettes))
    assert len(children) == 9 and f.shape[0] <= 50000 and f.min() >= 0 and f.max() < len(v)
    assert np.allclose(np.ptp(v, axis=0)[:2], [95.,15.6], atol=.005)
    assert abs(v[:,2].min() + 3.35) < .001 and v[v[:,2].argmax(),0] < -30
    assert c.shape == up.shape == f.shape and np.any(c != up)
    e1, e2 = v[f[:,1]] - v[f[:,0]], v[f[:,2]] - v[f[:,0]]
    assert np.all(np.linalg.norm(np.cross(e1,e2),axis=1) > 1e-9)
    path = Path(__file__).with_name('cycle_ship.npz')
    np.savez_compressed(path, vertices=v, faces=f, colors=c, colors_up=up)
    with np.load(path, allow_pickle=False) as out:
        assert all(np.array_equal(x, out[k]) for k,x in zip(('vertices','faces','colors','colors_up'),(v,f,c,up)))
    print('Exported vessel:', v.shape, f.shape, v.min(axis=0), v.max(axis=0),
          np.count_nonzero(np.any(c != up,axis=1)), 'repainted faces')


if __name__ == '__main__':
    extract()
