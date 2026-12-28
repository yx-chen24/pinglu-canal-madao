"""Independent inspection of the saved .blend from the viewer and water side.
All tests run on evaluated geometry. They catch broken assembly, not design error.
"""
import bpy,sys,math,json,statistics,hashlib
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
from collections import Counter,defaultdict
R=Path(__file__).resolve().parents[1]
QA=R/'references'/'核验'
if '--staging' in sys.argv:QA=QA/'调试'
blend=(QA if '--staging' in sys.argv else R/'output')/'Madao.blend'
bpy.ops.wm.open_mainfile(filepath=str(blend),load_ui=False,use_scripts=False)
sc=next(s for s in bpy.data.scenes if s.name.startswith('01 '))
bpy.context.window.scene=sc
graph=bpy.context.evaluated_depsgraph_get()
trees={}
cams={ob.name.split()[0]:ob for ob in sc.objects if ob.type=='CAMERA'}
objects=[ob for ob in sc.objects if ob.type=='MESH' and not ob.hide_render and 'count' not in ob]
def box(o):
    a=[o.matrix_world@Vector(v) for v in o.bound_box]
    return tuple((min(p[i] for p in a),max(p[i] for p in a)) for i in range(3))
limits={o:box(o) for o in objects}
def surface(o):
    if o not in trees:
        oo=o.evaluated_get(graph)
        inv=oo.matrix_world.inverted()
        trees[o]=(BVHTree.FromObject(o,graph),inv,inv.to_3x3())
    return trees[o]
def column(x,y,top=128.,low=15.,include=(),exclude=()):
    hits=[]
    for o,((x0,x1),(y0,y1),(z0,z1)) in limits.items():
        if not x0<=x<=x1 or not y0<=y<=y1 or z0>top or z1<low:continue
        if (include and not o.name.startswith(include)) or (exclude and o.name.startswith(exclude)):continue
        t,inv,rot=surface(o)
        p,_,_,_=t.ray_cast(inv@Vector((x,y,top)),rot@Vector((0,0,-1)))
        if p is not None:
            z=(o.matrix_world@p).z
            if low<=z<=top+.001:hits.append((round(z,4),o.name))
    return max(hits,default=(-999.,'–'))
n=Counter();bad=defaultdict(list);stats={}
def require(tag,ok,detail):
    n[tag]+=1
    if not ok:bad[tag].append(detail)
def near(a,b,t=.02):return abs(a-b)<t
# Sample *both* sides of the central guide near the junction. The solid
# upstream wedge is deliberately different; no test expects water behind it.
for x in range(216,699,3):
    for s in (-1,1):
        for yy in (28,36,46):
            h,name=column(x,yy*s,44.)
            require('下游双线引航路径',near(h,35.),(x,yy*s,h,name))
for x in range(-736,-204,3):
    for s in (-1,1):
        for yy in (25,37,48):
            h,name=column(x,yy*s,64.)
            require('上游双线引航路径',near(h,62.10),(x,yy*s,h,name))
# Chamfers at both ends of each solid guide should leave the correct water.
for d,p,z,h in [(1,196,35.,39.5),(-1,-204,62.1,66.8)]:
    for s in (-1,1):
        for q in range(2,176,2):
            x=p+d*q
            inner=54+q/6.
            a,o=column(x,s*(inner-.28),h+.04)
            b,nm=column(x,s*(inner+.50),h+.04)
            require('主导航墙迎水侧',near(a,z,.04),(x,s,round(inner,2),a,o))
            require('主导航墙压顶',near(b,h,.04),(x,s,round(inner,2),b,nm))
        # Each bank has 13 numbered stations and a landing at the end.
        for j in range(13):
            u=p+d*(179.+25*j)
            a,o=column(u,s*85.62,h+.065)
            require('四段靠泊栈桥',near(a,h+.042,.08),(u,s,a,o))
        for j in range(12):
            u=p+d*(191.5+25*j)
            a,o=column(u,s*84.77,h-1.44)
            require('靠船墩之间的水面',near(a,z,.02),(u,s,a,o))
# Along the spill channel there must be no submerged steps protruding in the open reach.
for x in range(-155,283,2):
    for y in (176.5,190.58,204.5):
        h,name=column(x,y,55.5)
        require('中间渠道连续水面',near(h,52.2,.005),(x,y,h,name))
for y in (180,190.5,201.):
    for v in (-2.,0.,2.):
        h,name=column(-159.61,y+v,74.)
        require('泄水闸三处斜罩',65<h<73 and name.startswith('泄水闸背面'),(y,v,h,name))
# Access road. Ray origins are below overhead machinery, and above rails/
# bodywork. A hidden driving lane across a tower, a bollard, a curb, etc.
# changes the first hit and fails this inspection.
for y in range(68,218):
    f=min(1.,max(0.,(y-113.)/43.))
    centre=-191.347-2.452*f*f*(3.-2.*f)
    for delta in (-1.25,0.,1.25):
        h,name=column(centre+delta,y+.23,76.10)
        require('左岸坝顶通道',73.45<h<73.71,(round(centre+delta,3),y,h,name))
for y in range(-205,324):
    for x in (205.,206.,207.1,209.,210.92,212.,213.):
        h,name=column(x,y+.29,73.,exclude=('桥上车辆',))
        level=69+max(0.,y+.29-251.)*.0205
        require('交通桥双向车道',level-.034<h<level+.092,(x,y,h,name))
sys.path.insert(0,str(R/'src'))
from tailwater import road_section
from lookout import sections,point,profile
for i in range(501,720):
    p,w=road_section(i+.24)
    for off in (-.88,-.6,-.31,0.,.31,.6,.88):
        x,y,z=p(w*off)
        h,name=column(x,y,z+1.7)
        require('临水公路路面及村口接缝',z-.098<h<z+.079,(i,off,h-z,name))
for k,((a,z),(b,h)) in enumerate(zip(sections,sections[1:])):
    count=(1,77,1,51,1,33,1)[k]
    for j in range(count):
        for u in (-.525,0,.525):
            x,y,_=point(a+(b-a)*(j+.49)/count,u,0.)
            ref=profile(a+(b-a)*(j+1)/count)
            h,name=column(x,y,ref+1.01)
            require('观景坡踏步和休息平台',abs(h-ref)<.028 and name.startswith('观景坡 · 三级'),(k,j,u,h,ref,name))
for j in range(-39,123):
    u=j*.25
    if abs(u)<.85:continue
    for t in (39.67,40.15,40.63):
        x,y,_=point(t,u,0)
        h,name=column(x,y,88.)
        require('观景坡横向步道无覆土',name.startswith('观景坡 · 横向步道'),(t,u,h,name))
for t in (39.50,39.72,40.16,40.55,40.84):
    for u in (3.16,3.4,3.64):
        x,y,_=point(t,u,0)
        h,name=column(x,y,75.82)
        require('跨沟盖板下方过水空间',75.59<h<75.68 and name.startswith('观景坡 · 砌石排水槽'),(t,u,h,name))
for k in ['W','W2']:
    x,y,h=cams[k].location
    z,name=column(x,y,h+.5)
    stats[k+' 视点距地高度_m']=round(h-z,2)
    require('观景坡取景点高差',1.05<h-z<2.4,(k,h-z,name))
# Looking through the open gates from the near road, check the sloped
# deck ties, without counting the intended gate itself as an obstruction.
for y in (-104.,106.):
    for j in range(81):
        x=184.75+.245*j
        h,name=column(x,y,72.72,exclude=('闸区入口 · 伸缩围栏',) if 201.93<x<202.57 else ())
        if 201.93<x<202.57:continue
        target=min(69.,66.827+(x-184.41)*.12737)
        require('交通桥至闸区接坡',near(h,target,.057),(round(x,3),y,h,name))
# Locate bridge deck and abutments from the source polygon instead of using
# the construction function. External, elevated aspect. No clearance claim.
meta=json.loads((R/'references/local.json').read_text('utf8'))
poly=meta['local']['wildlife'][:4]
ox,oy=[sum(k[i] for k in poly)*.25 for i in (0,1)]
dx,dy=[poly[1][i]-poly[0][i] for i in (0,1)]
l=math.hypot(dx,dy);dx/=l;dy/=l
for j in range(-119,120,2):
    for d in (-8.7,0,8.7):
        h,name=column(ox+dx*j-dy*d,oy+dy*j+dx*d,111,include=('生态廊桥 · 覆土桥面',))
        require('生态廊桥连续覆土',near(h,109.43,.11),(j,d,h,name))
for j in range(-37,38,2):
    for d in (-9,0,9):
        h,name=column(ox+dx*j-dy*d,oy+dy*j+dx*d,69.)
        require('生态廊桥桥下航道',near(h,62.1),(j,d,h,name))
for x,y,z in ((-164,37,61.),(-164,-37,61.),(176,37,50.),(176,-37,50.)):
    require('闸首门体存在',any(abs(o.location.x-x)<1000 and o.name.startswith('人字门叶') and
                     limits[o][1][0]-.5<=y<=limits[o][1][1]+.5 and limits[o][2][0]<z<limits[o][2][1]
                     and limits[o][0][0]-2<=x<=limits[o][0][1]+2 for o in objects),(x,y,z))
# Use actual world-space bounds of each hull. Rigging is checked separately
# from the visible hull, since it is supposed to cross the gap to the pier.
hulls=sorted([(o.name,limits[o]) for o in objects if o.name.startswith('篷布散货驳船') and o.name.endswith('舷侧与甲板')])
require('靠泊船数量',len(hulls)==6,len(hulls))
stats['靠泊船范围']=[]
for i,(name,((x0,x1),(y0,y1),(z0,z1))) in enumerate(hulls):
    z=35 if x0>0 else 62.10
    stats['靠泊船范围'].append([name,*[round(v,2) for v in (x0,x1,y0,y1,z0,z1)]])
    require('靠泊船吃水与泊位',z0<z<z1 and max(abs(y1),abs(y0))<82.90,(name,z,z0,z1,y0,y1))
    for name2,((a,b),(c,d),_) in hulls[i+1:]:
        require('靠泊船间距',x1<a or b<x0 or y1<c or d<y0,(name,name2))
# Five downslope drains seen across the right-hand side of the photograph.
# Probe their beds at 0.5 m intervals against the independent hill mesh.
for x,y0,run in [(264,229.999,24),(294,238.425,33),(362,241.296,33),(432,224.081,33),(454,215.829,24)]:
    for q in range(2*run):
        y=y0+.25+q*.5
        bed,name=column(x,y,92.,include=('跌水沟、槽壁与汇水井',))
        h,_=column(x,y,92.,include=('左岸 · 库区及丘陵',))
        require('弯岸排水槽与坡面衔接',h>20 and .03<bed-h<.285,(x,y,bed,h,name))
# First object along a sightline. Use the full scene, including instancing.
def sight(view,target,expected):
    c=cams[view]
    v=Vector(target)-c.location
    hit,point,normal,j,ob,mat=sc.ray_cast(graph,c.location,v.normalized(),distance=v.length+6.)
    name=ob.name if hit else '–'
    require('关键物体可见 '+view,hit and name.startswith(expected),(view,target,name))
    stats.setdefault('特征视线',[]).append([view,list(target),name,[round(u,3) for u in point] if hit else []])
for view,items in {
    'X2':[((373,208,38),'跌水'),((373,173,38),'跌水'),((349,226,35),'下游引航道')],
    'O2':[((-185.5,204.46,84.),'单孔移动门机')],
    'O4':[((-158.4,y,67.63),'泄水闸背面') for y in (180,190.5,201)],
    'Y2':[((1678,-230,97.5),'旧州'),((400,85.41,37.),'停泊墩')],
    'Y':[((308,0,38.89),'辅导航墙')],
    'X3':[((366.7,209.27,41.2),'跌水'),((279.04,209.5,51.8),'跌水'),((378.74,144.4,36.3),'分隔岛')],
    'D4':[((-7.26,-134.,61.12),'阀站排架'),((-24.97,-158.92,50.6),'省水池'),((64.34,-88.23,58.21),'圆柱支承')],
    'W3':[((614.86,181.5,54.29),'观景坡 · 三级踏步'),((614.85,178.99,52.94),'观景坡 · 砌石排水槽')],
    'Y3':[((337.31,61.15,35.),'下游引航道'),((383.,113.93,35.38),'分隔岛')],
    'W2':[((416.32,124.84,35.69),'分隔岛'),((295.31,200.24,39.29),'跌水')],
    'V2':[((ox,oy,107.66),'生态廊桥')],
    'W':[((372.94,173,38),'跌水'),((372.94,208,38),'跌水'),((295,194,43.3),'跌水'),((212.01,220.57,58.39),'导航墩双薄壁墩')]
    }.items():
    for target,expected in items:sight(view,target,expected)
ref=json.loads((R/'references/bridge_shot.json').read_text('utf8'))
sc.render.resolution_x=1080;sc.render.resolution_y=1440
def pixel(cam,p):
    q=world_to_camera_view(sc,cam,Vector(p))
    return q.x*1080,(1-q.y)*1440
err=[math.dist(pixel(cams['W'],p[:3]),p[3:]) for p in ref['marks_xyz_uv']]
stats['同组拟合控制点回投']={'像幅':[1080,1440],'点数':len(err),'中位数_px':round(statistics.median(err),3),
                     '最大值_px':round(max(err),3),'限制':'同组拟合点仅用于确认相机参数，没有独立检验工程坐标。'}
require('实拍视角保持',statistics.median(err)<5,statistics.median(err))
total=sum(n.values())
print('PROBES',total,'BAD',sum(map(len,bad.values())))
for k,seq in bad.items():print('ERROR',k,len(seq),seq[:6])
report={'scope':'模型几何与指定机位抽查，不能视作实测、结构安全或水力验证。','model':blend.name,
        'sha256':hashlib.sha256(blend.read_bytes()).hexdigest(),'tested':total,'groups':dict(n),'metrics':stats,
        'failures':dict(bad),'passed':not bad}
(QA/'site.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),'utf8')
if bad:raise AssertionError('Inspection failures, see site.json')

