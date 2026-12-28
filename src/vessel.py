"""Generic inland container ship for scale. Metres, +Y forward, Z=0 waterline."""
import math
import random
import bpy
from mathutils import Vector


def build_vessel():
    root = bpy.data.objects.new('内河集装箱船 · 95 m | 船首 +Y', None)
    root.empty_display_type = 'PLAIN_AXES'
    root.empty_display_size = 2.0
    root['类型'] = '通用比例参照船，非特定实船复刻'
    root['长宽吃水_m'] = [95., 15.6, 3.35]
    bpy.context.collection.objects.link(root)
    mats = {}
    rng = random.Random(4167)

    def paint(key, color, rough=.56, metal=.13):
        srgb = [int(color[i:i+2], 16) / 255 for i in (0, 2, 4)]
        rgba = tuple(v/12.92 if v <= .04045 else ((v+.055)/1.055)**2.4 for v in srgb) + (1.,)
        m = bpy.data.materials.new('船 | '+key)
        m.diffuse_color, m.roughness, m.metallic = rgba, rough, metal
        m.use_nodes = True
        bsdf = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
        for k, v in (('Base Color', rgba), ('Roughness', rough), ('Metallic', metal)):
            bsdf.inputs[k].default_value = v
        mats[key] = m

    for k, c in {
        '船壳':'1B3548', '防污漆':'B44F39', '防滑甲板':'3E7269', '面漆':'EDEFE8',
        '护栏':'DFE5DC', '安全黄':'F1B448', '救生橙':'E86328', '舷灯绿':'148679',
        '机房':'BFCBC7', '舷灯红':'BB362B', '箱边':'69808A',
    }.items():
        paint(k, c)
    paint('舷窗', '254759', .2, .42)
    paint('钢索', '82919A', .43, .48)
    paint('橡胶', '1C2529', .85, .01)
    palette = ['335B75','34747F','A74D39','BABDB3','A54B37','516985','345671',
               'B67A4D','48716C','7B3940','D3D5CA','486F91']
    for i, color in enumerate(palette):
        paint('箱 %02d'%i, color, .68)
        roof = ''.join('%02x'%min(255, int(color[j:j+2], 16)+17) for j in (0, 2, 4))
        paint('箱顶 %02d'%i, roof, .66)

    # Each batch becomes one selectable mesh, with material slots local to that part.
    verts, faces, index, slots = [], [], [], {}

    def face(m, ids):
        faces.append(tuple(ids))
        index.append(slots.setdefault(m, len(slots)))

    def finish(part):
        mesh = bpy.data.meshes.new('船 | '+part)
        mesh.from_pydata(verts, [], faces)
        for key in slots:
            mesh.materials.append(mats[key])
        mesh.polygons.foreach_set('material_index', index)
        mesh.update()
        ob = bpy.data.objects.new(mesh.name, mesh)
        bpy.context.collection.objects.link(ob)
        ob.parent = root
        verts.clear()
        faces.clear()
        index.clear()
        slots.clear()

    def strip(m, a, b, n):
        for i in range(n):
            q = (i+1) % n
            face(m, (a+i, a+q, b+q, b+i))

    def box(m, x, y, z, w, d, h):
        v = len(verts)
        verts.extend((x+a*w/2, y+b*d/2, z+c*h/2) for c in (-1, 1)
                     for a, b in ((-1,-1), (1,-1), (1,1), (-1,1)))
        face(m, (v+3,v+2,v+1,v))
        strip(m, v, v+4, 4)
        face(m, (v+4,v+5,v+6,v+7))

    def tube(m, a, b, r, n=6):
        a, b = Vector(a), Vector(b)
        axis = (b-a).normalized()
        first = axis.orthogonal().normalized()*r
        second = axis.cross(first)
        v = len(verts)
        for c in (a, b):
            for i in range(n):
                angle = math.tau*i/n
                verts.append(tuple(c+first*math.cos(angle)+second*math.sin(angle)))
        face(m, reversed(range(v,v+n)))
        strip(m, v, v+n, n)
        face(m, range(v+n, v+2*n))

    def ring(m, x, y, z, r, thickness, rescue=False):
        v = len(verts)
        for i in range(16):
            t = math.tau*i/16
            for j in range(6):
                u = math.tau*j/6
                d = r+thickness*math.cos(u)
                verts.append((x+thickness*math.sin(u), y+d*math.cos(t), z+d*math.sin(t)))
        for i in range(16):
            strip('面漆' if rescue and i%4 == 0 else m, v+6*((i+1)%16), v+6*i, 6)

    def rail(path, h=1.04, spacing=2.25, m='护栏'):
        for a, b in zip(path, path[1:]):
            a, b = Vector(a), Vector(b)
            for ratio in (.49, 1.):
                off = Vector((0,0,h*ratio))
                tube(m, a+off, b+off, .031, 5)
            count = max(1, math.ceil((a-b).length / spacing))
            for i in range(count):
                p = a.lerp(b, i/count)
                tube(m, p, p+Vector((0,0,h)), .036, 5)
        p = Vector(path[-1])
        tube(m, p, p+Vector((0,0,h)), .036, 5)

    # Longitudinal frame samples (station, half breadth, sheer). The waterline
    # is a separate paint band, with no transparent hull or water surface.
    stations = [(-47.5,5.3,1.5), (-47.25,6.3,1.5), (-46.2,7.2,1.5),
                (-44.2,7.59,1.5), (-41.,7.66,1.5), (31.9,7.66,1.5),
                (34.2,7.58,1.91), (36.4,7.36,2.3), (38.8,6.87,2.3),
                (41.4,5.97,2.3), (43.6,4.65,2.3), (45.2,3.23,2.3),
                (46.5,1.66,2.3), (47.5,.09,2.3)]
    profile = [(side, *st) for side in (1,-1)
               for st in (stations if side == 1 else reversed(stations))]
    n = len(profile)
    for z, flare, shorten, mat in [(-3.35,.68,1.,'防污漆'),(-3.13,.87,.87,'防污漆'),
            (-2.65,.96,.72,'防污漆'),(-2.1,.985,.56,'防污漆'),(-.3,.996,.35,'防污漆'),
            (.38,1.,.21,'防污漆'),(.52,1.,.18,'面漆'),(1.,1.,.1,'船壳'),(None,1.,0,'船壳')]:
        v = len(verts)
        for s,y,w,h in profile:
            end = max(0., (abs(y)-30)/17.5)
            dx = 1-shorten*end**1.6*(.68 if y>0 else .29)
            dy = shorten*end**2*(2.5 if y>0 else -4.)
            verts.append((s*w*flare*dx, y-dy, h if z is None else z))
        if v:
            strip(mat, v-n, v, n)
        else:
            for i in range(n//2-1):
                face(mat, (i, n-1-i, n-2-i, i+1))
    for i in range(n//2-1):
        face('防滑甲板',(v+i,v+i+1,v+n-2-i,v+n-1-i))
    # Upstands, raised forecastle bulwark and gunwale capping.
    for inset, level, mat in [(0.,0.,None), (.015,1.,'船壳'),
                             (.18,1.,'面漆'), (.18,0.,'机房')]:
        v = len(verts)
        for s,y,w,h in profile:
            height = .24 + .54*min(1.,max(0.,(y-31.9)/4.5))
            verts.append((s*(w-min(w*.65,inset)), y-inset*y/47.5, h+level*height))
        if mat:
            strip(mat, v-n, v, n)
    strip('船壳', v, v-3*n, n)
    finish('型线船壳及艏楼')

    for s in (-1,1):
        box('橡胶', s*7.715,-4.,1.36,.170,73.,.16)
        box('安全黄',s*6.65,.15,1.512,.065,62.,.022)
        rail([(s*7.38,-43,1.5),(s*7.38,31.9,1.5),(s*7.29,34.2,1.91),(s*7.08,36.4,2.3)])
        for y in (-40,-30,-18,-6,6,18,30):
            ring('橡胶',s*7.715,y,.89,.355,.085)
            tube('钢索',(s*7.72,y,1.25),(s*7.33,y,1.73),.042)
        for y in (-35.,25.):
            for i in range(4):
                box('面漆',s*7.666,y+.045*(i%2),.64+.17*i,.025,.23,.065)
        rail([(s*7.38,-43,1.5),(s*6.95,-46,1.5),(s*5.2,-47.14,1.5),(0.,-47.14,1.5)])
    finish('舷侧走道 · 防撞轮胎')

    # A low coaming and hatch-cover grid beneath 20 and 40 ft containers.
    box('船壳',0,0,1.63,12.94,62.4,.28)
    for s in (-1,1):
        box('安全黄',s*6.405,0,1.795,.09,62.3,.05)
        box('箱边',0,s*31.1,1.80,12.85,.16,.06)
    finish('舱盖')
    # Indented rib profiles only on exposed container faces, modelled to cast
    # short shadows without making thousands of individual objects.
    def grooves(m, origin, axis, across, outward, count):
        p, a, b, norm = map(Vector,(origin,axis,across,outward))
        v = len(verts)
        for i in range(count):
            for off, height in ((.01,.001),(.16,.037),(.77,.037),(.92,.001)):
                q = p+a*((i+off)/count)+norm*height
                verts.extend((tuple(q),tuple(q+b)))
        for t in range(v, len(verts)-2, 2):
            face(m, (t,t+2,t+3,t+1))

    levels = [[2,3,3,3,2], [2,3,3,3,2], [3,3,3,3,3], [3,3,3,3,3],
              [2,3,3,2,2], [2,3,3,2,2], [2,2,2,2,2], [2,2,2,2,2],
              [2,2,2,2,2], [2,2,2,2,2]]
    for layer in range(3):
        for col in range(5):
            for row in range(0,10,2):
                if levels[row][col] <= layer:
                    continue
                spans = (2,) if rng.random() < .48 else (1,1)
                for j,span in enumerate(spans):
                    idx = rng.randrange(len(palette))
                    m, top = '箱 %02d'%idx, '箱顶 %02d'%idx
                    x = (col-2)*2.515
                    y = (row+j+span/2-5)*6.192
                    z = 1.79+layer*2.61+1.295
                    length = 6.058 if span == 1 else 12.192
                    box(m,x,y,z,2.438,length,2.59)
                    if layer+1 == levels[row][col]:
                        grooves(top,(x+1.11,y-length/2+.1,z+1.295), (0,length-.2,0),
                                (-2.22,0,0),(0,0,1),12*span)
                        for s in (-1,1):
                            box(m,x+s*1.165,y,z+1.303,.106,length,.026)
                    for s in (-1,1):
                        if 0 <= col+s < 5 and levels[row][col+s] > layer:
                            continue
                        grooves(m,(x+s*1.219,y-length/2+.14,z-s*1.19),(0,length-.28,0),
                                (0,0,2.38*s),(s,0,0),14*span)
                        for t in (-1,1):
                            box(m,x+s*1.231,y+t*(length/2-.06),z,.035,.12,2.59)
                            box(m,x+s*1.231,y,z+t*1.245,.035,length,.10)
                    # Door hardware on the visible ends of the stacks.
                    for s in (-1,1):
                        other = row+j-1 if s<0 else row+j+span
                        if 0 <= other < len(levels) and levels[other][col] > layer:
                            continue
                        end = y+s*(length/2+.018)
                        box('船壳',x,end,z,.034,.035,2.45)
                        for off in (-.93,-.3,.3,.93):
                            box('钢索',x+off,end,z,.04,.046,2.43)
                        for t in (-1,1):
                            box(m,x,end,z+t*1.24,2.43,.046,.11)
        finish('集装箱 · 第%d层'%(layer+1))

    # Stern accommodation block and bridge. Bridge eyes clear the highest tier.
    box('船壳',0,-39.2,1.78,11.35,11.2,.56)
    for i in range(3):
        z = 2.06+2.48*i
        y = -39.2+.36*i
        w,d = 10.75-i*.56, 10.39-i*1.12
        box('面漆',0,y,z+1.17,w,d,2.34)
        box('防滑甲板',0,y,z+2.405,w+.62,d+.66,.15)
        for s in (-1,1):
            for j in range(4):
                box('舷窗',s*w*.5,y+(j-1.28)*1.56,z+1.38,.065,.96,.76)
            box('机房',s*(w/2+.03),y-d/2+1.01,z+1.,.09,.85,2.0)
            box('舷窗',s*(w/2+.084),y-d/2+1.01,z+1.48,.035,.5,.52)
            for j in range(-3,4):
                box('舷窗',j*1.25,y+s*d/2,z+1.39,.86,.068,.74)
            if i<2:
                box('防滑甲板',s*5.51,y,z+2.41,2.0,d+.7,.14)
                for k in range(-1,2):
                    tube('面漆',(s*(w/2-.02),y+k*3.,z+1.53),
                         (s*6.32,y+k*3.,z+2.36),.075)
                rail([(s*4.86,y-d/2-.25,z+2.48),(s*6.45,y-d/2-.25,z+2.48),
                      (s*6.45,y+d/2+.25,z+2.48),(s*4.86,y+d/2+.25,z+2.48)],.98)
                ring('救生橙',s*6.5,y+1.05,z+3.02,.33,.079,True)
    for s in (-1,1):
        # Twin exhausts outboard of the bridge.
        box('船壳',s*4.36,-44.,6.03,1.46,1.39,8.75)
        box('防污漆',s*4.36,-44.,10.41,1.48,1.42,1.16)
        box('橡胶',s*4.36,-44.,11.1,1.49,1.44,.31)
        for dx in (-.32,.32):
            tube('钢索',(s*4.36+dx,-44.,11.23),(s*4.36+dx,-44.,11.93),.24,12)
            tube('橡胶',(s*4.36+dx,-44.,11.93),(s*4.36+dx,-44.,11.95),.175,12)
        # Life raft canister cradles aft.
        for y in (-45.95,-45.):
            box('面漆',s*2.01,y,1.77,1.62,.81,.48)
            tube('救生橙',(s*2.01-.86,y,2.25),(s*2.01+.86,y,2.25),.38,12)
            for dx in (-.52,.52):
                box('钢索',s*2.01+dx,y,2.25,.085,.75,.76)
        # Vertical ladders on the stepped aft face.
        for i in range(3):
            back = -44.56+i*.92
            x = s*2.61
            base = 2.06+i*2.48
            for dx in (-.28,.28):
                tube('钢索',(x+dx,back,base),(x+dx,back,base+2.94),.035)
            for step in range(8):
                box('钢索',x,back,base+.26+step*.31,.60,.065,.051)
    finish('尾楼 · 舷窗与烟囱')

    box('面漆',0,-37.04,9.54,13.7,6.29,.24)
    box('防滑甲板',0,-37.04,9.68,13.62,6.23,.05)
    box('面漆',0,-37.12,10.17,10.0,4.51,1.)
    box('舷窗',0,-37.12,11.29,10.02,4.54,1.33)
    for s in (-1,1):
        for j in range(-4,5):
            box('面漆',j*1.24,-37.12+s*2.27,11.29,.092,.115,1.35)
        for j in (-1,0,1):
            box('面漆',s*5.01,-37.12+j*1.2,11.29,.11,.085,1.35)
        rail([(s*5.02,-40.05,9.7),(s*6.7,-40.05,9.7),(s*6.7,-34.03,9.7),
              (s*5.02,-34.03,9.7)],1.04)
        box('舷灯绿' if s>0 else '舷灯红',s*6.7,-34.53,10.8,.23,.33,.23)
    box('面漆',0,-37.12,12.07,10.99,5.37,.24)
    box('防滑甲板',0,-37.12,12.21,10.76,5.17,.05)
    for s in (-1,1):
        box('机房',s*3.16,-38.19,12.54,1.64,1.36,.62)
        for i in range(6):
            box('钢索',s*3.16,-38.7+i*.20,12.86,1.29,.10,.035)
        tube('护栏',(s*4.98,-39.42,12.2),(s*4.98,-39.42,14.98),.04)
    tube('面漆',(0,-37.75,12.2),(0,-37.75,15.62),.116,10)
    for s in (-1,1):
        tube('面漆',(s*1.13,-38.6,12.21),(0,-37.75,14.48),.075)
    box('面漆',0,-37.75,14.53,3.96,.23,.17)
    box('机房',0,-37.75,15.75,.48,.42,.36)
    box('面漆',0,-37.75,15.99,2.84,.32,.15)
    finish('驾驶台 · 雷达及边灯')

    # Mooring and anchoring deck, forward signal post and paired cable drums.
    for s in (-1,1):
        for x,y,z in [(s*5.69,39.,2.3),(s*3.18,43.1,2.3),(s*6.36,-44.9,1.5)]:
            box('安全黄',x,y,z+.09,.72,1.43,.18)
            for d in (-.35,.35):
                tube('船壳',(x,y+d,z+.16),(x,y+d,z+.72),.19,8)
                tube('船壳',(x,y+d,z+.72),(x,y+d,z+.82),.26,8)
        x, y = s*3.18, 37.68
        box('船壳',x,y,2.54,3.44,1.47,.48)
        tube('钢索',(x-1.58,y,3.22),(x+1.58,y,3.22),.5,12)
        for off in (-1.49,-.8,.8,1.49):
            tube('安全黄',(x+off-.075,y,3.22),(x+off+.075,y,3.22),.68,12)
        for j in range(9):
            tube('船壳',(x-.72+j*.17,y,3.22),(x-.64+j*.17,y,3.22),.53,12)
        tube('橡胶',(x,y,3.67),(x,41.15,2.45),.115,8)
        tube('钢索',(x,41.15,2.3),(x,41.15,2.51),.42,10)
        box('面漆',s*1.46,40.64,2.54,1.45,1.99,.48)
        box('机房',s*1.46,40.64,2.81,1.54,2.08,.1)
    tube('面漆',(0,44.81,2.3),(0,44.81,6.9),.102,8)
    for s in (-1,1):
        tube('钢索',(s*1.24,44.29,2.3),(0,44.81,5.85),.046)
    box('面漆',0,44.81,5.88,2.49,.18,.14)
    tube('安全黄',(0,44.81,6.9),(0,44.81,7.15),.15,8)
    finish('艏甲板 · 锚机与系泊设备')
    return root
