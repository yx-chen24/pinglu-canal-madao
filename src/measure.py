"""Independently gauge the saved structure using world-space surface intersections.

blender -b --factory-startup --python-exit-code 1 --python src/measure.py
Append '-- --dry-run' to run the same geometric checks without writing JSON.
No construction modules, material labels or stored component dimensions are used.
"""
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
MODEL = ROOT / ('references/核验/调试' if '--staging' in sys.argv else 'output') / 'Madao.blend'
REPORT = (MODEL.parent if '--staging' in sys.argv else ROOT / 'references' / '核验') / 'measured.json'
TOL = .0005     # Numerical geometry check only, not survey or fabrication accuracy.
STEP = .0002    # Exit the just-hit surface before continuing the same ray.
DRY = '--dry-run' in sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else False
report = {
    'file': MODEL.name, 'blender': bpy.app.version_string, 'units': 'm',
    'method': 'World-space BVH rays against evaluated structural meshes of scene 01, including bevels.',
    'scope': 'Measures nominal model geometry. Does not validate as-built precision or hydraulic performance.',
    'tolerance_m': TOL, 'lanes': [], 'failed': [], 'checked': 0, 'max_dimension_error_m': 0.,
}
axes = (Vector((1,0,0)), Vector((0,1,0)), Vector((0,0,1)))


def check(key, value, target, exact=False):
    report['checked'] += 1
    error = abs(value-target)
    if not exact:
        report['max_dimension_error_m'] = max(report['max_dimension_error_m'],error)
    if not math.isfinite(value) or (error != 0 if exact else error >= TOL):
        report['failed'].append(dict(check=key, measured=value, expected=target))
    return value if exact else round(value, 6)


def mesh(prefix, side=None):
    names = [o for o in scene.objects if o.type == 'MESH' and o.name.startswith(prefix)
             and (side is None or any(side in c.name for c in o.users_collection))]
    if len(names) != 1:
        raise ValueError(f'{prefix}/{side}: expected one mesh, got {[o.name for o in names]}')
    ob = names[0].evaluated_get(graph)
    m = ob.to_mesh()
    try:
        points = [ob.matrix_world @ v.co for v in m.vertices]
        return BVHTree.FromPolygons(points, [tuple(p.vertices) for p in m.polygons])
    finally:
        ob.to_mesh_clear()


def hit(tree, xyz, axis, direction):
    p = tree.ray_cast(Vector(xyz), axes[axis]*direction, 400.)[0]
    if p is None:
        raise ValueError(f'Missing surface from {xyz} along axis {axis}, sign {direction}')
    return p[axis]


def span(tree, xyz, axis):
    return hit(tree,xyz,axis,-1), hit(tree,xyz,axis,1)


def xsections(tree, y, z):
    """Ordered X crossings including the actual two end faces of the slab."""
    x = -151.
    out = []
    while x < 151.:
        p = tree.ray_cast(Vector((x,y,z)), axes[0], 151.-x)[0]
        if p is None:
            break
        out.append(p.x)
        if p.x+STEP <= x or len(out)>1000:
            raise ValueError(f'Non-advancing ray at {(x,y,z)}')
        x = p.x + STEP
    if len(out) < 2 or len(out)%2:
        raise ValueError(f'Odd or missing intersections at Y={y}, Z={z}: {out}')
    return out


def cross_section(tree, x, y, spec, key):
    lo, hi = span(tree,(x,y,20.13),1)
    centre = (lo+hi)/2
    bottom, top = span(tree,(x,centre,20.13),2)
    width, height, level = spec
    return {'centre_y': check(key+'/axis', centre, y),
            'width': check(key+'/width', hi-lo, width),
            'height': check(key+'/height', top-bottom, height),
            'floor_z': check(key+'/floor', bottom,level),
            'soffit_z': check(key+'/soffit',top,level+height)}


def cover_zone(caps, y, interval, floor_z, key):
    x0,x1 = interval
    x = (x0+x1)/2
    # Midspan between support piers. Probe the two skirts separately.
    left, right = span(caps,(x,y,25.865),1)
    ztop = hit(caps,(x,y,29.),2,-1)
    soffit = hit(caps,(x,y,25.06),2,1)
    clearances = [hit(caps,(x,q,25.06),2,1)-floor_z for q in (left+.125,right-.125)]
    return {'x_range':[round(x0,6),round(x1,6)],'width':round(right-left,6),
            'top_z':check(key+'/top',ztop,26.), 'rise':check(key+'/rise',ztop-floor_z,1.),
            'plate_thickness':round(ztop-soffit,6),
            'skirt_clearances':[check(key+'/skirt'+str(i),h,.45) for i,h in enumerate(clearances)]}


def slots(base, caps, y, floor_z, key):
    # Do not use a list of expected hole centres. Discover every gap in the
    # slab along X, then group the measured holes by actual cover extents.
    xs = xsections(base,y,23.71)
    gaps = list(zip(xs[1:-1:2],xs[2:-1:2]))
    check(key+'/slot_count',len(gaps),48,True)
    check(key+'/structural_length',xs[-1]-xs[0],282.)
    for yy, zz in ((y-1.95,22.68),(y+1.95,24.82)):
        a = xsections(base,yy,zz)
        check(key+'/crossings',len(a),len(xs),True)
        if len(a)==len(xs):
            check(key+'/wall_alignment',max(abs(i-j) for i,j in zip(a,xs)),0.)
    edges = xsections(caps,y,25.865)
    zones = list(zip(edges[0::2],edges[1::2]))
    check(key+'/zone_count',len(zones),4,True)
    table = []
    for i, (p,q) in enumerate(zones,1):
        zkey = f'{key}/zone{i}'
        zone = cover_zone(caps,y,(p,q),floor_z,zkey)
        group = [(a,b) for a,b in gaps if p<a<b<q]
        check(zkey+'/slot_count',len(group),12,True)
        centres, widths, lengths = [],[],[]
        for j,(a,b) in enumerate(group,1):
            skey = f'{zkey}/slot{j}'
            cx = (a+b)/2
            c,d = span(base,(cx,y,23.77),1)
            # A genuine through-slot reaches the gallery floor from above.
            check(skey+'/open_down',hit(base,(cx,y,25.2),2,-1),17.)
            check(skey+'/axis',(c+d)/2,y)
            centres.append(cx)
            widths.append(check(skey+'/width',b-a,.22))
            lengths.append(check(skey+'/length',d-c,5.))
        zone.update({'centres_x':[round(x,6) for x in centres],
                     'widths_x':widths, 'lengths_y':lengths,
                     'pitch_x':[check(zkey+'/pitch'+str(j),r-l,4.5)
                                for j,(l,r) in enumerate(zip(centres,centres[1:]),1)]})
        table.append(zone)
    check(key+'/under_cover',sum(len(t['centres_x']) for t in table),len(gaps),True)
    return {'row_y':round(y,6),'slots':len(gaps),'zones':table}


def measure_lane(side,sgn,central):
    base = mesh('底板及闸底纵支廊道',side)
    caps = mesh('四区段出水孔与消能盖板',side)
    roof = mesh('Ⅰ · 组合池与顶板',side)
    lane = {'bank':side,'centre_y':sgn*37.,'sections':[],'rows':[],'pool_slab':[]}
    report['lanes'].append(lane)
    # These stations are between outlets and away from the cross-feeders.
    for x in (-86.37,-34.2,34.2,86.37):
        key = f'{side}/x{x}'
        section = {
            'x': x,
            'main': [cross_section(central,x,sgn*c,(6.6,9.5,13.),f'{key}/main{c}')
                     for c in (4.02,12.28)],
            'longitudinal':cross_section(base,x,sgn*37.,(6.,9.5,13.),key+'/longitudinal'),
            'outlet': [cross_section(base,x,sgn*c,(5.,5.5,17.),f'{key}/outlet{c}')
                       for c in (28.5,45.5)],
        }
        lane['sections'].append(section)
        for y in (sgn*72.,sgn*89.,sgn*105.):
            low = hit(roof,(x,y,44.),2,1)
            high = hit(roof,(x,y,51.),2,-1)
            lane['pool_slab'].append({'x':x,'y':y,
                'soffit_z':check(f'{key}/pool{y}/soffit',low,46.85),
                'top_z':check(f'{key}/pool{y}/top',high,48.65),
                'thickness':check(f'{key}/pool{y}/thickness',high-low,1.8)})
    for r in lane['sections'][0]['outlet']:
        y = r['centre_y']
        floor_z = hit(base,(-86.37,y,27.),2,-1)
        check(f'{side}/floor{y}',floor_z,25.)
        lane['rows'].append(slots(base,caps,y,floor_z,f'{side}/row{y}'))
    lane['slot_count'] = check(side+'/slots',sum(r['slots'] for r in lane['rows']),96,True)


def wet_edges():
    """Probe each wetted upstream and downstream skin, clear of the centre seal and hinges."""
    gaps=[]
    for bank,sy,stage in [('左岸',37.,59.4),('右岸',-37.,38.2)]:
        chamber=mesh('闸室 · '+('一线' if sy>0 else '二线'))
        for name,end,x,d,h in [('上游','上闸首',-194.,1,62.10),('下游','下闸首',191.,-1,35.)]:
            outside=mesh('闸首水面 · '+name)
            for leaf,sign in [('左',1),('右',-1)]:
                plate=mesh('人字门叶 · '+leaf,end+' · '+('一线 · 左岸' if sy>0 else '二线 · 右岸'))
                for surface,u,direction,z in ((outside,x,d,h-.12),(chamber,0.,-d,stage-.12)):
                    if z < (49.8 if end=='上闸首' else 26.):continue
                    for off in (3.,6.,9.,12.,15.):
                        y=sy+off*sign
                        wx=hit(surface,(u,y,z),0,direction)
                        lo,hi=span(plate,(wx,y,z),0)
                        for gap in (wx-lo,hi-wx):
                            assert .14 < gap < .22, (bank,end,leaf,off,z,gap)
                            gaps.append(gap)
    report['water_to_gate']={'locations':len(gaps)//2,'min_x_embed_m':round(min(gaps),5),'max_x_embed_m':round(max(gaps),5),
        'scope':'Water termination inside upstream skin. Excludes joints, seals, dry faces and the low chamber below the upper sill.'}


if __name__ == '__main__':
    try:
        bpy.ops.wm.open_mainfile(filepath=str(MODEL), load_ui=False, use_scripts=False)
        scene = next(sc for sc in bpy.data.scenes if sc.name.startswith('01'))
        bpy.context.window.scene = scene
        graph = bpy.context.evaluated_depsgraph_get()
        report['scene'] = scene.name
        check('unit_scale',scene.unit_settings.scale_length,1.,True)
        central = mesh('中墩 · 40 m')
        for bank, sign in [('左岸',1),('右岸',-1)]:
            measure_lane(bank,sign,central)
        wet_edges()
        report['total_slots'] = check('total_slots',sum(l['slot_count'] for l in report['lanes']),192,True)
    except Exception as exc:
        report['failed'].append({'exception':repr(exc)})
        raise
    finally:
        report['passed'] = not report['failed']
        report['max_dimension_error_m'] = round(report['max_dimension_error_m'],9)
        if not DRY:
            REPORT.parent.mkdir(exist_ok=True)
            REPORT.write_text(json.dumps(report,ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf-8')
        print('Geometry checks:',report['checked'],'max |delta| (m):',report['max_dimension_error_m'],
              'slots by lane:',[l.get('slot_count') for l in report['lanes']],'failures:',len(report['failed']))
    if report['failed']:
        raise ValueError(report['failed'][:6])
