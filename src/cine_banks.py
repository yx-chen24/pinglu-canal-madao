"""06 外景的分级边坡与山林。只增加独立的点云、几何节点和原型。

实拍参考 references/现场对照/{trial_madao,outbound_madao,dec_madao}.png。
保留工程坡的开敞基调、露土区和截水沟。仅以现有地形三角面为基底，
不改动 DSM 或桥岸线。林相、株高及覆盖率按照片近似，非实测植被清单。
"""
from math import cos, sin, tau, hypot
from random import Random

import bpy
import numpy as np
from mathutils import Vector, Quaternion
from mathutils.bvhtree import BVHTree

GROUP = '光影 · 岸坡草灌与丘陵次生林'
Z = Vector((0, 0, 1))
TERRAIN = ('右岸 · 分水岭切坡', '左岸 · 库区及丘陵')


def _triangles(o):
    # Read the same diagonal as Blender, so even the toe and narrow terraces
    # coincide with the rendered mesh. No dependency on the generating scripts.
    m = o.data
    co = np.empty((len(m.vertices), 3), np.float32)
    m.vertices.foreach_get('co', co.ravel())
    a = np.asarray(o.matrix_world, dtype=np.float32)
    co = co @ a[:3, :3].T + a[:3, 3]
    tri = np.empty((len(m.loop_triangles), 3), np.int32)
    m.loop_triangles.foreach_get('vertices', tri.ravel())
    return co, tri


def _exclude(scene):
    # A vertical projection protects roads even when they sit over a cutting.
    # Keep all drains, overpasses and adjacent parapets clear of canopy edges.
    reserve = ('桥头接线与观景台联络路', '检修便道与边坡截水沟', '跌水沟、槽壁与汇水井',
               '临水公路 · 路面与支挡', '观景坡 ·', '旧州 · S81双幅桥面与接线',
               '生态廊桥 · 覆土桥面', '村道 · 巷口', '坡面标识 · 支撑')
    points, faces, base = [], [], 0
    for o in scene.objects:
        if o.type != 'MESH' or not o.name.startswith(reserve):
            continue
        co, tri = _triangles(o)
        co[:, 2] = 0
        p = co[tri]
        a, b = p[:, 1]-p[:, 0], p[:, 2]-p[:, 0]
        keep = abs(a[:, 0]*b[:, 1]-a[:, 1]*b[:, 0]) > 1e-7
        points.append(co)
        faces.append(tri[keep]+base)
        base += len(co)
    return BVHTree.FromPolygons(np.concatenate(points).tolist(),
                                np.concatenate(faces).tolist(), all_triangles=True)


def _roots(o, bank, rng, paths, bins):
    co, tri = _triangles(o)
    ids = np.empty(len(tri), np.int32)
    o.data.loop_triangles.foreach_get('material_index', ids)
    # First vertex of each cross-section is on the hardscape side.
    foot = co[np.r_[True, np.diff(co[:, 0]) != 0]]
    assert np.all(np.diff(foot[:, 0]) > 0)
    v = co[tri]
    normals = np.cross(v[:, 1]-v[:, 0], v[:, 2]-v[:, 0])
    area = normals[:, 2].astype(float)
    normals /= np.maximum(1e-6, np.linalg.norm(normals, axis=1))[:, None]
    center = v.mean(axis=1)
    x, y, h = center.T
    # Contours sampled on both banks. Shrubs on grassed cells, occasional
    # tufts on recovering bare soil. Do not disturb concrete, netting, the
    # already detailed lay-by, overlook, or the special bridge-bank surfaces.
    scrub = ((ids == 0) | (ids == 1)) & (abs(x) < 1260)
    wooded = (ids == 2) & (abs(x) < 4220) & (abs(y) < 2540)
    close = (x/1580)**2+(y/1080)**2 < 1.
    # Distant stands favour exposed upper slopes over the valley floor.
    for k, mask, n in ((0, scrub, 37700), (1, wooded & close, 7700),
                       (2, wooded & ~close & (h > 97), 9600)):
        faces = np.flatnonzero(mask & (normals[:, 2] > .67) & (area > 1e-5))
        w = area[faces]
        f = rng.choice(faces, size=n, p=w/w.sum())
        a, b = rng.random((2, n))
        outside = a+b > 1
        a[outside], b[outside] = 1-a[outside], 1-b[outside]
        pos = np.einsum('ij,ijk->ik', np.stack([1-a-b, a, b], axis=1), v[f])
        px, py, pz = pos.T
        offset = bank*(py-np.interp(px, foot[:, 0], foot[:, 1]))
        # Leave the bench, headwall, building sites and village plots open.
        valid = (offset > [11.2, 53., 97.][k]) & (pz > np.where(px < -204, 66.1, 39.1))
        valid &= ~((px > 177) & (px < 244) & (abs(py) < 297))
        valid &= ~((px > -599) & (px < -364) & (py < -186) & (py > -273))
        valid &= ~((px > -21) & (px < 164) & (py < -202) & (py > -322))
        valid &= ~((px > -548) & (px < -308) & (py > 269) & (py < 401))
        valid &= ~((px > -37) & (px < 758) & (py > 236) & (py < 386))
        valid &= ~((px > 40) & (px < 350) & (py > 353) & (py < 570))
        valid &= ~((px > 186) & (px < 724) & (py > 0) & (py < 273))
        valid &= ~((px > -1628) & (px < -1347) & (py > -740) & (py < -498))
        valid &= ~((px > 1485) & (px < 1819) & (py > -633) & (py < 23))
        # Two spatial wavelengths, with phase-warped edges and small gaps.
        # Lighter colonies remain local instead of random dots everywhere.
        dx = px/(1, 4, 10)[k]
        dy = py/(1, 4, 10)[k]
        band = np.sin(dx*.101+dy*.136+np.sin(dy*.35))+.64*np.cos(dy*.21-dx*.063)
        band += .64*np.sin(.42*dx-.24*dy)+.38*np.cos(.96*dx+.51*dy)
        tint = np.cos(.075*dx+.182*dy)+.68*np.sin(.063*dy-.053*dx)
        valid &= (band+rng.uniform(-.7, .7, n) > (.04, .25, .21)[k])
        if k == 0:
            valid &= (ids[f] == 0) | (rng.random(n) < .36)
            valid &= (offset-11) % 21 < 16.5
        scales = rng.uniform(.65, 1.27, n)*(1+.093*band)
        az = rng.random(n)*tau
        shade = tint+rng.uniform(-.6, .6, n)
        for i in np.flatnonzero(valid):
            u, v0, z = pos[i]
            size = float(scales[i])
            if k == 0:
                variant = 2 if shade[i] > .71 or ids[f[i]] == 1 else int(shade[i] > -.47)
            else:
                variant = (3 if k == 1 else 5)+int(shade[i] > .18)
            margin = size*(1.7, 1.7, 1.25, 6.9, 6.9, 12., 12.)[variant]+.48
            if paths.find_nearest((u, v0, 0.), margin)[0] is not None:
                continue
            # Root mats follow the actual face, not a smoothed slope estimate.
            # Far crowns stand upright. Their trunks start inside the hill.
            q = Quaternion(Z, float(az[i]))
            if k == 0:
                q = Z.rotation_difference(Vector(normals[f[i]])) @ q
            bins[variant].append(((u, v0, z), size, tuple(q.to_euler())))


def _foliage():
    m = bpy.data.materials.new('岸坡 · 叶面透光')
    m.use_nodes = True
    m.diffuse_color = (.067, .13, .044, 1.)
    graph = m.node_tree
    graph.nodes.clear()

    def add(kind, x, y):
        node = graph.nodes.new(kind)
        node.location = (x, y)
        return node

    leaf = add('ShaderNodeVertexColor', -560, 140)
    leaf.layer_name = '叶色'
    front = add('ShaderNodeBsdfDiffuse', -304, 170)
    rear = add('ShaderNodeBsdfTranslucent', -304, -40)
    mix = add('ShaderNodeMixShader', -75, 120)
    out = add('ShaderNodeOutputMaterial', 152, 120)
    mix.inputs[0].default_value = .14
    for index, shader in enumerate((front, rear), 1):
        graph.links.new(leaf.outputs[0], shader.inputs[0])
        graph.links.new(shader.outputs[0], mix.inputs[index])
    graph.links.new(mix.outputs[0], out.inputs['Surface'])
    return m


# Cool broadleaf, lighter scrub, grass seed heads, and several local canopy
# colours. RGB values are in sRGB. More light reaches the upper sprays.
_PALETTE = (
    '25391c 324823 415624 516830 677a39 77884b',
    '354427 465725 546b31 637a39 7a8e45 91a65a',
    '484b28 5e642e 71793c 81854a 9b9956 c8b980',
    '1c3426 253f28 314d32 405d3e 57794b 76905c',
    '2a3e21 374c26 405d31 577338 697f40 8b9c55',
    '233828 273e2b 334d34 3e5839 4a6a46 5e754b',
    '283d24 324b27 415b2e 536939 65793f 758747',
)


def _rad(t):
    return Vector((cos(t), sin(t), 0.))


def _prototype(k, mat, label):
    rnd = Random(178241+k)
    u = rnd.uniform
    vertices, faces, colors = [], [], []
    palette = [tuple(c/255. for c in bytes.fromhex(h))+(1.,)
               for h in (_PALETTE[k]+' 4e4937').split()]

    def poly(points, indices, hue):
        start = len(vertices)
        vertices.extend(points)
        for face in indices:
            faces.append(tuple(start+i for i in face))
            colors.extend([palette[hue]]*len(face))

    def stem(root, tip, radius, hue=6):
        sides = [_rad(j*tau/4)*radius for j in range(4)]
        poly([root+p for p in sides]+[tip+p*.31 for p in sides],
             [(j, (j+1)%4, 4+(j+1)%4, 4+j) for j in range(4)], hue)

    def crown(p, r, h, shade, fine):
        # Irregular, overlapping branch masses. Never use scaled spheres.
        n = 7 if fine else 5
        a = u(0, tau)
        lean = _rad(a)*r*.24
        ring = [p+_rad(a+i*tau/n)*u(.68, 1.15)*r+Z*(h*u(-.29, .26)) for i in range(n)]
        top, bottom = p+Z*h+lean, p-Z*h*.93
        poly(ring+[bottom], [((i+1)%n, i, n) for i in range(n)], max(0, shade-1))
        for i, pt in enumerate(ring):
            poly([pt, ring[(i+1)%n], top], [(0, 1, 2)], min(5, shade+rnd.choice((0, 0, 1))))
            if fine:
                for j in range(4):
                    t = a+(i+u(-.59, .59))*tau/n
                    root = pt.lerp(top, u(.09, .91))
                    axis = _rad(t)*r*u(.26, .54)+Z*h*u(-.21, .32)
                    side = _rad(t+1.571)*r*u(.09, .31)
                    mid = root+axis*.48+Z*h*.15
                    poly([root, mid-side, root+axis, mid+side, mid+Z*h*.106],
                         [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)],
                         min(5, shade+rnd.randint(0, 2)))

    if k < 2:
        for j in range(12):
            t = 2.39996*j
            d = .84*(j/11)**.5
            root = _rad(t)*d-Z*.25
            q = root+_rad(t)*.119+Z*(u(.5, .82)-.16*d)
            stem(root, q, .035)
            crown(q, u(.28, .43), u(.24, .38), rnd.randint(1, 3), True)
    elif k == 2:
        for j in range(13):
            root = _rad(2.39996*j)*(.52*(j/12.)**.5)
            height = u(.4, .93)
            for i in range(29):
                t = 2.4*i+u(-.27, .27)
                width = _rad(t+1.57)*u(.011, .039)
                length = u(.19, .46)
                dz = height*u(.5, 1.14)
                end = root+length*_rad(t)+Z*dz
                mid = root+_rad(t)*length*.28+Z*dz*.8
                foot = root-Z*.18
                poly([foot-width*.4, foot+width*.4, mid-width, mid+width, end],
                     [(0, 1, 3, 2), (2, 3, 4)], rnd.randrange(5))
            if j % 3 == 1:
                tip = root+Z*height*1.24+Vector((.16, 0, 0))
                stem(root-Z*.12, tip, .007, 3)
                for i in range(7):
                    out = tip+_rad(i*2.4)*u(.042, .084)+Z*u(.14, .25)
                    poly([tip, out-_rad(i)*.018, out+_rad(i)*.018], [(0, 1, 2)], 5)
    else:
        # A narrower emergent layer breaks up the pre-existing round crowns.
        # Large, simple stands are limited to distant high ground.
        near = k < 5
        for j in range(3 if near else 6):
            t = j*2.39996
            root = _rad(t)*j*(1.49 if near else 1.23)
            h = u(10.4, 16.4) if near else u(10., 17.)
            top = root+_rad(t)*.62+Z*h
            stem(root-Z*(3.8 if near else 7.8), top, .159 if near else .27)
            for i in range(10 if near else 6):
                angle = i*2.39996+j
                f = i/(9 if near else 5)
                d = _rad(angle)*u(.7, 1.24)*(1-f*.57)*(1.33 if near else 1.92)
                p = root.lerp(top, .51+.49*f)+d
                if near:
                    stem(root.lerp(top, .39+.49*f), p, .065)
                r = u(1.03, 1.52) if near else u(2.04, 2.99)
                crown(p, r, r*u(.87, 1.47), int(1.32+2.26*f+u(-.45, .71)), near)

    mesh = bpy.data.meshes.new(label+' · 叶簇')
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    mesh.materials.append(mat)
    attr = mesh.color_attributes.new(name='叶色', type='BYTE_COLOR', domain='CORNER')
    attr.data.foreach_set('color_srgb', np.asarray(colors, dtype=np.float32).ravel())
    proto = bpy.data.objects.new(label+' · 原型', mesh)
    proto.hide_viewport = True
    proto.hide_render = True
    return proto


def _node_group():
    tree = bpy.data.node_groups.new('岸坡 · 按坡面法向散布', 'GeometryNodeTree')
    api = tree.interface.new_socket
    api(name='Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    proto = api(name='原型', in_out='INPUT', socket_type='NodeSocketObject')
    api(name='Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    tree.is_modifier = True

    def node(kind, x, y):
        n = tree.nodes.new(kind)
        n.location = (x, y)
        return n

    inp = node('NodeGroupInput', -620, 240)
    out = node('NodeGroupOutput', 330, 240)
    info = node('GeometryNodeObjectInfo', -392, 162)
    info.inputs['As Instance'].default_value = True
    inst = node('GeometryNodeInstanceOnPoints', 20, 240)
    link = tree.links.new
    link(inp.outputs['原型'], info.inputs['Object'])
    link(inp.outputs[0], inst.inputs['Points'])
    link(info.outputs['Geometry'], inst.inputs['Instance'])
    for i, (key, field, kind) in enumerate([('株幅', 'Scale', 'FLOAT'), ('坡向', 'Rotation', 'FLOAT_VECTOR')]):
        attr = node('GeometryNodeInputNamedAttribute', -390+194*i, -130)
        attr.data_type = kind
        attr.inputs['Name'].default_value = key
        link(attr.outputs['Attribute'], inst.inputs[field])
    link(inst.outputs['Instances'], out.inputs[0])
    return tree, proto.identifier


def apply(scene):
    """Add the bank layer to the specified exterior scene only, and return counts."""
    existing = next((c for c in scene.collection.children if c.get('cine_bank_layer')), None)
    if existing:
        return {o['种类']: o['丛数'] for o in existing.objects if '丛数' in o}
    rng = np.random.default_rng(90828)
    paths = _exclude(scene)
    bins = [[] for _ in range(7)]
    for i, name in enumerate(TERRAIN):
        obj = next(o for o in scene.objects if o.name.startswith(name))
        _roots(obj, 2*i-1, rng, paths, bins)
    layer = bpy.data.collections.new(GROUP)
    layer['cine_bank_layer'] = True
    scene.collection.children.link(layer)
    library = bpy.data.collections.new('坡地植物 · 隐藏原型')
    layer.children.link(library)
    tree, socket = _node_group()
    mat = _foliage()
    counts = {}
    names = ('阴坡低灌', '向阳草灌', '芒草与枯穗', '林缘窄冠', '林间新梢', '远岭深林', '远岭次生林')
    for k, (name, roots) in enumerate(zip(names, bins)):
        if not roots:
            continue
        proto = _prototype(k, mat, name)
        library.objects.link(proto)
        mesh = bpy.data.meshes.new(name+' · 根点')
        co, scales, rot = zip(*roots)
        mesh.from_pydata(co, [], [])
        mesh.attributes.new('株幅', 'FLOAT', 'POINT').data.foreach_set(
            'value', np.asarray(scales, dtype=np.float32))
        mesh.attributes.new('坡向', 'FLOAT_VECTOR', 'POINT').data.foreach_set(
            'vector', np.asarray(rot, dtype=np.float32).ravel())
        mesh.update()
        obj = bpy.data.objects.new(f'{name} · {len(roots):,} 丛', mesh)
        obj['丛数'] = counts[name] = len(roots)
        obj['种类'] = name
        layer.objects.link(obj)
        mod = obj.modifiers.new('按坡面成片栽植', 'NODES')
        mod.node_group = tree
        mod[socket] = proto
    print('CINE BANKS', sum(counts.values()), counts, flush=True)
    return counts
