"""Peripheral DEM and engineered cut. DSM used only outside the rebuilt prism."""
from palette import *
from tailwater import shore,road_y,road_h
import numpy as np
import json
from pathlib import Path
from functools import lru_cache
home=Path(__file__).resolve().parents[1]/'references'
dem=np.load(home/'relief.npz')['heights']
meta=json.loads((home/'local.json').read_text(encoding='utf8'))
points=sorted([tuple(q) for q in meta['local']['canal'] if abs(q[0])>855]+[(-740.,0.),(740.,0.)])
P='10 远山与近岸工程边坡'
# The mapped bridge polygon includes the abutment approaches. Only its centre
# and orientation are used. The deck and clear span have published dimensions.
ec=np.array(meta['local']['wildlife'][:4])
ex,ey=ec.mean(axis=0).tolist()
edx,edy=((ec[1]-ec[0])/np.linalg.norm(ec[1]-ec[0])).tolist()
def ecology_xy(u,v):
    return (ex+edx*u-edy*v,ey+edy*u+edx*v)
def ecology_uv(x,y):
    return (edx*(x-ex)+edy*(y-ey),-edy*(x-ex)+edx*(y-ey))
def saturate(t):return min(1.,max(0.,t))
def mix(a,b,t):return a+(b-a)*saturate(t)
def smooth(t):
    t=saturate(t);return t*t*(3-2*t)
def base_z(x,y):
    u=min(dem.shape[1]-1.001,max(0.,(x+6200)*.05));v=min(dem.shape[0]-1.001,max(0.,(y+3600)*.05))
    i=int(u);j=int(v)
    return mix(mix(float(dem[j,i]),float(dem[j,i+1]),u-i),mix(float(dem[j+1,i]),float(dem[j+1,i+1]),u-i),v-j)
@lru_cache(maxsize=9000)
def axis(x):
    if abs(x)<=740:return 0.
    i=max(0,min(len(points)-2,sum(k[0]<x for k in points)-1))
    def dv(i):
        v=points[min(i+1,len(points)-1)];w=points[max(0,i-1)]
        return (v[1]-w[1])/(v[0]-w[0]) if abs(points[i][0])>740 else 0
    a,b=points[i];c,d=points[i+1];u=saturate((x-a)/(c-a))
    cy=mix(b,d,smooth(u))+(c-a)*u*(1-u)*((1-u)*dv(i)-u*dv(i+1))
    if abs(x-ex)<245:cy=mix(cy,ey-(x-ex)*edx/edy,1.-smooth((abs(x-ex)-67.)/178.))
    return cy
def half(x):
    b=mix(105.5,72+8*sin(x*.013)+9*cos(x*.003),smooth((abs(x)-739)/450))*(1+.18*abs(axis(x+1)-axis(x-1))*.5)
    if abs(x-ex)<192:b=mix(b,47./edy,1-smooth((abs(x-ex)-56)/136.))
    return b
def cut(x,s):
    if abs(x)>=740:return half(x),66.8 if x<0 else 39.5
    if -204<=x<=196:return (218 if s==1 else 178),(62 if s==1 else 53)
    u=abs(x-(-204 if x<0 else 196))
    if s>0:
        if x>196:return shore(x)+5.7,39.5
        line=[(-198,208),(-258,194),(-360,147),(-440,131),(-540,103)]
        width=line[0][1] if abs(x)<=abs(line[0][0]) else 103
        for (a,y),(b,v) in zip(line,line[1:]):
            if abs(a)<=abs(x)<=abs(b):width=mix(y,v,(x-a)/(b-a))
        return mix(width+4+max(0,214-width)*max(0,1-u/28),105.5,(abs(x)-600)/140),66.8 if x<0 else 39.5
    return mix(178,104,(u-20)/185)+1.5*saturate((abs(x)-600)/140),(66.8 if x<0 else 39.5)
# Local, photo-guided routes. Their outer tie-ins are illustrative.
# Cubic interpolation keeps the approach grades continuous at abutments.
def _route_y(x,knots):
    if x<=knots[0][0]:return knots[0][1]
    if x>=knots[-1][0]:return knots[-1][1]
    for i,((a,ya),(b,yb)) in enumerate(zip(knots,knots[1:])):
        if x<=b:
            def slope(i):
                if i<=0 or i>=len(knots)-1:return 0.
                return (knots[i+1][1]-knots[i-1][1])/(knots[i+1][0]-knots[i-1][0])
            u=(x-a)/(b-a)
            return mix(ya,yb,smooth(u))+(b-a)*u*(1-u)*((1-u)*slope(i)-u*slope(i+1))
@lru_cache(maxsize=2000)
def access(x,s):
    if s<0:
        if x<191 or x>876:return None
        y=_route_y(x,((191,-217),(220,-217),(261,-209),(322,-192),(415,-166),
                     (502,-154),(582,-144),(726,-119),(813,-109.1),(876,-109.1)))
        g=smooth((x-743)/103)
        y=mix(y,axis(x)-cut(x,-1)[0]-4.8,g)
        z=mix(68.74,39.5,smooth((x-222)/486))
        return y,z,1.-smooth((x-842)/34)
    if x< -796 or x> -416:return None
    y=_route_y(x,((-796,109),(-724,128),(-641,153),(-590,175),(-556,198),
                  (-534,245),(-519,293),(-502,326),(-486,339),(-416,339)))
    y=mix(axis(x)+cut(x,1)[0]+4.8,y,smooth((x+796)/90))
    # Short vertical curves at top and bottom of the service road.
    t=saturate((x+753)/265)
    a=.12
    q=t*t/(2*a) if t<a else (t-a/2 if t<1-a else 1-a-(1-t)**2/(2*a))
    return y,mix(66.8,93.41,q/(1-a)),smooth((x+796)/28)
def _grade(x,s):
    if x<-204:
        if s>0:return 66.80+6.58*smooth((x+348)/143.)
        return 66.80
    if x>196:
        run=211 if s<0 else 278
        return 39.5+26.3*smooth(1-max(0,x-218)/run)
    z=62. if s>0 else 53.
    if s<0:
        # Longitudinal road traverses the back of the basin. Ease the
        # gradients by starting the approach ramps further from the heads.
        return z+(66.8-z)*smooth(1-(x+204)/178)+(65.8-z)*smooth(1-(196-x)/171)
    return 66.02+7.36*smooth(1-max(0,x+146.)/171.)-.22*smooth((x-101.)/95.)
@lru_cache(maxsize=4096)
def limit_cut(x,s):
    # Structural benches die out tier-by-tier against the surrounding DSM.
    foot=axis(x)+s*cut(x,s)[0]
    dz=base_z(x,foot+135*s)-_grade(x,s)
    return min(165.,max(32.,30+1.53*dz+7*sin(.018*x)+3*cos(.041*x)))
def clear_route(x,y,s,clearance=0.):
    if abs(x-ex)<185:
        eu,ev=ecology_uv(x,y)
        if abs(eu)<143 and abs(ev)<12+clearance:return False
    # Keep the Jiuzhou highway deck clear of tree crowns.
    u,v=(x-1678.12)*.39378+(y+229.97)*.91920,-(x-1678.12)*.91920+(y+229.97)*.39378
    if -406<u<245 and abs(v)<22+clearance:return False
    road=access(x,s)
    if road and abs(road[0]-y)<clearance+5.7:return False
    if s<0 and -583<x<-381 and -257<y<-192:return False
    if s<0 and -1<x<142 and -300<y<-205:return False
    if s<0 and 183<x<231 and y> -234:return False
    if s>0:
        if 494<x<740 and y<max(220,road_y(x)+11+clearance):return False
        if 513<x<711 and 158<y<272+clearance:return False
        if 215<x<=494 and y<shore(x)+33+clearance:return False
        if -10-clearance<x<210 and 254-clearance<y<380+clearance:return False
        if 96-clearance<x<274+clearance and 332<y<538+clearance:return False
        if 203<x<513+clearance and 245-clearance<y<338+clearance:return False
        if 490<x<624+clearance and 269-clearance<y<351+clearance:return False
        if abs(x-209)<12+clearance and y<353:return False
        if -497-clearance<x<-348+clearance and 306-clearance<y<368+clearance:return False
    return True

def ground(x,y):
    s=1 if y>axis(x) else -1
    start,_=cut(x,s);v=max(0,abs(y-axis(x))-start)
    z=_grade(x,s)
    raw=base_z(x,y)
    v0=max(0,v-11.)
    k=int(v0/21)*17+min(17.,v0%21)
    slope=k*(.606 if s<0 else .528)
    # Keep the first benches straight. Offset only the natural hillside.
    texture=1.06*sin(x*.067+y*.031)*sin(y*.096)+.49*cos(x*.259-y*.117)+.51*sin(y*.36+x*.037)
    rough_raw=raw+texture
    g=mix(z+slope,min(z+slope,raw),smooth((v-30.)/65.))
    g=mix(g,rough_raw,smooth((v-95.)/137.))
    # Avoid exposing the older river bed behind the artificial approach.
    g=max(g,z-1.55-smooth((v-130.)/100.)*35.)
    # Smooth transition from hard apron near the abutment to low settlement terrace
    if -115<x<310 and 218<y<447:
        a=smooth((x+115)/126)*smooth((310-x)/82)*smooth((y-218)/54)*smooth((447-y)/70)
        g=mix(g,69.96+math.sin(x*.022+y*.013)*1.43+.011*(y-312),a)
    if 50<x<566 and 215<y<595:
        a=smooth((x-50)/46)*smooth((335-x)/50)*smooth((y-295)/43)*smooth((595-y)/60)
        b=smooth((x-180)/40)*smooth((566-x)/58)*smooth((y-215)/34)*smooth((388-y)/55)
        target=70.17+.017*(y-313)-.0171*max(0,x-209)+.48*math.sin(.042*x+.01*y)
        g=mix(g,target,max(a,b))
    if 433<x<688 and 235<y<405:
        a=smooth((x-433)/58)*smooth((688-x)/72)*smooth((y-235)/53)*smooth((405-y)/54)
        g=mix(g,65.3+.009*(y-307),a)
    if abs(x-209)<40 and y>214:
        w=smooth((y-214)/23)*smooth((342-y)/20)*smooth((40-abs(x-209))/30)
        g=mix(g,68.638+.0205*max(0,y-251),w)
    if 136<x<281 and y<-169:
        a=smooth((x-136)/50)*smooth((281-x)/45)*smooth((-y-169)/23)*smooth((y+253)/24)
        g=mix(g,68.74,a)
    if -532<x<-315 and 267<y<411:
        a=smooth((x+532)/38)*smooth((-315-x)/38)*smooth((y-267)/44)*smooth((411-y)/41)
        g=mix(g,93.4,a)
    # Ease the two edge roads into the terrain, keeping the whole formation
    # clear of the bank. Leave the ordinary towpath elevation alone at joins.
    road=access(x,s)
    if road:
        ry,height,fac=road
        w=abs(y-ry)
        crown=smooth((w-5.5)/max(12.,min(32.,1.75*abs(height-g))))
        g=mix(g,height,(1-crown)*smooth((v-.5)/1.6)*fac)
    if v<11:
        g=mix(_grade(x,s),g,smooth((v-7.9)/3.1))
    if s>0 and 196<=x<740:
        # Sloping outer bank and the service road at the bottom of the photo.
        # The 35 m contour comes from the photograph, upper benches are estimated.
        if x<501:
            high=39.5+min(v,10)*.75+max(0,min(v-12,12))*.94+max(0,v-26)*.73
            # Keep the first bench at a continuous grade where the canal bends.
            # Otherwise the generic 8 m towpath causes a step below the last chute.
            ramp=mix(min(g,high),high,smooth((x-379)/52)*(1-smooth((x-463)/35)))
            g=mix(g,ramp,1-smooth((v-25)/12))
            # The left abutment is a narrow cut. From the east pavement
            # the drop and both walls are visible, so the terrace cannot
            # extend over the bank. Wrap two benches around its corner.
            if 214<x<282 and y<284:
                q=max(0.,x-215.15-.34*max(0.,y-259.))
                a=max(0.,q-2.45*smooth((q-10.3)/2.45)-2.36*smooth((q-24.6)/2.36))
                shelf=max(44.8,69.06-.858*a)
                g=mix(g,min(g,shelf),(1.-smooth((x-242.)/37.))*(1.-smooth((y-259.)/21.)))
        if 469<x<740:
            u=max(4.,road_y(x)-start)
            deriv=road_y(x+.5)-road_y(x-.5)
            rh=road_h(x+max(-9,min(9,(y-road_y(x))*deriv/(1+deriv**2))))
            slope=(rh-39.5)*min(1,v/max(1,u-8.5))
            z0=39.5+slope+.15*sin(.19*x+.14*y)*smooth(v/5)
            if abs(y-road_y(x))<12.15:z0=rh-.19
            if 495<x<637 and y<road_y(x)-9.4:
                # Narrow, grassed shoulder outside the road. Retaining curb
                # follows this bench, above a sloping bank to the water.
                d=(road_y(x)-y)/hypot(1,deriv)
                lift=(2.01+.28*sin(x*.069))*smooth((d-7.8)/9.8)*(1.-smooth((d-21)/18.))
                z0+=lift*smooth((x-495)/16)*smooth((637-x)/20)*smooth(v/13.)
            if y>=road_y(x)+12.15:
                z0=min(g,rh-.19+.304*(y-road_y(x)-12.15))
            g=mix(g,z0,smooth((x-469)/32)*smooth((740-x)/40)*(1-smooth((y-road_y(x)-69)/39)))
    if s>0 and 196.<=x<274. and 218.<y<261.:
        # Backfill behind the wing. Meet the top of the return along
        # its curved, uphill edge, and taper down to the outfall at x=259.
        end=228.62+.176*(259-x)
        sb=1.-smooth((x-257.)/14.)
        r=smooth((y-end+1.4)/3.3)*sb*(1.-smooth((y-247)/14.))
        top=_route_y(x,((196,66.36),(210,63.12),(224,59.37),(236,55.13),
                         (241,53.85),(259,47.58),(274,45.38)))
        g=mix(g,max(g,top+.346*max(0.,y-end)+.37),r)
    if s>0 and 556<x<797 and 140<y<285:
        # The two photographs show a grassed overlook above the road.
        # Fit a stepped cut to both estimated standing positions, not
        # the elevation of the unexcavated surface in the 30 m DSM.
        d=(x-592)*.777+(y-192)*.630
        tr=smooth((x-556)/38.)*smooth((797-x)/87.)*smooth((y-140)/44.)*smooth((285-y)/40.)
        tr*=smooth((d-6)/8.)*(1.-smooth((d-68)/33.))
        bench=_route_y(d,((0,52.1),(9.8,52.07),(19.,58.74),(29.7,66.21),
                          (32.4,66.34),(46.32,75.69),(48.6,75.87),(60.91,81.66),
                          (70.,82.17),(94.,87.49)))
        g=mix(g,bench+.069*cos(.44*x-.151*y),tr)
    if s>0 and -219<x<-151 and y>206.:
        g=mix(g,73.38,smooth((x+219)/17.)*smooth((-151-x)/12.)*smooth((250-y)/20.))
    # The camera on the upper service road stands in a gently sloping cut.
    if -151<=x<168 and 225<y<260.:
        g=mix(g,min(g,_grade(x,1)+max(0,y-229.)*.363),
              smooth((x+151.)/17.)*smooth((168.-x)/37.)*smooth((260.-y)/13.))
    # Shape a short saddle where the wildlife crossing meets each cut. Do not
    # let either spandrel row sink into the older, unexcavated DSM surface.
    if abs(x-ex)<228:
        eu,ev=ecology_uv(x,y)
        if abs(ev)<87 and 53<abs(eu)<170:
            h=66.80+42.68*smooth((abs(eu)-55)/72)
            if abs(eu)>111:h=mix(h,109.48,smooth((abs(eu)-111)/8.))
            fraction=(1-smooth((abs(ev)-16.)/71.))*(1-smooth((abs(eu)-126)/44))
            g=mix(g,h,fraction)
    if 194<x<225 and 235<y<332:
        # Clear both shoulders of the left abutment and the village tie-in.
        g=min(g,68.492+.0205*max(0,y-251)+max(0.,abs(x-209)-9.)*.725)
    if 593<x<673 and 156<y<226:
        from lookout import lower_to_steps
        g=lower_to_steps(x,y,g)
    return g

# Stepped catch drains are continuous at each working bench. Field images
# show widely spaced, sometimes skewed down-chutes, changing at the crest.
# Stations were interpreted visually, not surveyed.
@lru_cache(maxsize=2)
def drain_stations(s):
    right=(-1432,-1312,-1184,-1084,-968,-840,-704,-608,-484,-388,-296,-228,
           -136,-24,98,168,252,362,486,620,766,938,1090,1248)
    left=(-1360,-1192,-1040,-912,-800,-676,-558,-428,-316,-228,-130,-64,
          66,161,254,376,477,578,704,840,1016,1160,1280)
    return right if s<0 else left

def drain_x(station,s,v):
    r=station*.027+s*.73
    return station+(v-11)*(.145*sin(r)+.089*cos(1.7*r))

def _land_routes(b):
    t=batch(P,'桥头接线与观景台联络路')
    for s in (-1,1):
        if s<0:
            pts=[(220-11*cos(pi*i/36),-206-11*sin(pi*i/36),69.) for i in range(18)]
            for i in range(220,852,2):
                y,z,_=access(i,s)
                pts.append((i,y,z+.26))
        else:
            pts=[(x,*access(x,s)[:2]) for x in range(-795,-479,2)]
            pts=[(x,y,z+.29) for x,y,z in pts]
        prev=None
        for i,(x,y,z) in enumerate(pts):
            a=pts[max(i-1,0)];c=pts[min(i+1,len(pts)-1)]
            d=hypot(c[0]-a[0],c[1]-a[1]);nx=(a[1]-c[1])/d;ny=(c[0]-a[0])/d
            w=mix(4.7,3.54,smooth(i/24)) if s<0 else 3.22
            def pt(r,h):return (x+r*nx,y+r*ny,z+h)
            row=[pt(r,h) for r,h in ((-w-.91,-1.17),(-w-.44,-.04),(-w,-.03),(-w+.2,-.02),
                              (-w+.35,-.02),(-.067,0),(.067,0),(w-.35,-.02),(w-.2,-.02),
                              (w,-.03),(w+.44,-.04),(w+.91,-1.17))]
            if prev:
                for k in range(len(row)-1):
                    m=deep if k in (0,10) else (pavement if k in (1,9) else tarmac)
                    if k in (3,7):m=ivory
                    if k==5 and s<0 and (i%5<3 or i<28):m=gold
                    t.add(m,[prev[k],row[k],row[k+1],prev[k+1]],[(0,1,2),(0,2,3)])
                if 22<i<len(pts)-16 and (s>0 or x<713):
                    hand=1 if s<0 else -1
                    p=pt(hand*(w+.18),.65)
                    if i>23:t.beam(zinc,rail,p,.12,.23)
                    if i%2==0:t.box(steel,pt(hand*(w+.18),.20),(.11,.11,1.13))
                    rail=p
            prev=row

_bvh={}
def surface_z(x,y):
    """Actual triangulated terrain height. Used for shrubs and concrete toes."""
    s=1 if y>axis(x) else -1
    if s in _bvh:
        p,n,i,d=_bvh[s].ray_cast((x,y,840.),(0.,0.,-1.))
        if p is not None:return p.z
    return ground(x,y)

def hardscape():
    b=batch(P,'迎水坡脚与场地挡墙')
    verts=(list(range(-6160,-3740,40))+list(range(-3740,-1740,20))+list(range(-1740,-1280,4))+
           list(range(-1280,-1080,10))+list(range(-1080,1080,4))+
           list(range(1080,1880,10))+list(range(1880,5190,20))+list(range(5190,6200,10)))
    rail_blue=mat('生态廊桥桥下 · 蓝色钢护栏','1369a4',.4,.21)
    net=mat('生态廊桥桥下 · 防护网','2b8871',.89,0,1.68,.041,'1b5a44')
    for s in [-1,1]:
        rows=[]
        for x in verts:
            y0,z0=cut(x,s)
            dist=[0,1,3,6,9,11]+[11+21*n+v for n in range(7) for v in [4,9,13,17,19.5,21]]+list(range(162,332,5))+list(range(335,765,12))+list(range(765,1500,20))+list(range(1500,4500,45))
            row=[]
            for v in dist:
                y=axis(x)+s*(y0+v)
                if abs(y)>3550:break
                row.append((x,y,ground(x,y)))
            rows.append(row)
        # Ground shares vertices for smooth normal changes on ridgelines and true landform breaks.
        me=bpy.data.meshes.new('应用起伏 · N22E108');vv=[];ff=[];ids=[];k=[]
        for row in rows:k.append(len(vv));vv.extend(row)
        for i,(a,c) in enumerate(zip(rows,rows[1:])):
            for j in range(min(len(a),len(c))-1):
                p,q=k[i]+j,k[i+1]+j
                x,y,z=a[j]
                edge=limit_cut(x,s)+11*sin(x*.043+y*.029)+7*cos(y*.073)
                d0=dist[j]
                m=2 if d0>edge else (3 if j<5 else 0)
                if m==0 and 5<=j<47 and abs(x)<1330 and (j-5)%6 in (4,5):
                    # Only a few runs of exposed earth; continuous beige bands
                    # are not present between the channels in the aerial views.
                    if sin(.025*x+.033*y)+.56*cos(.049*y-.031*x)>.96:m=1
                if m==0 and abs(x)>1330 and d0>14:m=2
                if 230<y<360+19*sin(x*.046) and -20<x<458:m=0
                if 340<y<510+19*cos(x*.032) and 92<x<275:m=0
                if 243<y<355 and 440<x<620:m=0
                if 5<=j<33 and -600<x<-255 and s<0 and sin(x*.016+y*.036)+cos(y*.042+x*.063)>.63:m=1
                if s>0 and 196<x<740 and (d0<30 or (505<x<704 and y<road_y(x)+74)):m=0
                if s>0 and 196<x<267 and d0<17:m=4
                if s>0 and 267<=x<458 and d0<=28:m=0
                if s>0 and 209<x<252 and 2.6<=d0<=13:m=5
                if s>0 and 217<x<267 and d0>13 and y<278:m=7
                if s>0 and 266<x<502 and d0<35:m=7
                if s>0 and 490<x<646 and y<road_y(x)+35:m=7
                if s>0 and 588<x<709 and 148<y<240 and (x-592)*.777+(y-192)*.63>10:m=8
                if s>0 and 680<x<759 and 21<d0<44 and (x-713.)**2/1330.+(d0-31.)**2/84.<1.2:m=6
                if s<0 and 204<x<489 and j<5:m=0
                if abs(x-ex)<234 and 11<=d0<26 and 15<abs(ecology_uv(x,y)[1])<126:m=6
                ff.append((p,q,q+1,p+1) if s>0 else (p,p+1,q+1,q));ids.append(m)
        me.from_pydata(vv,[],ff)
        for m in (grass,earth,land,rock,conc):me.materials.append(m)
        if s>0:me.materials.append(mat('局部护坡网','2b9581',.86,0,.47,.05,'196652'))
        if s<0:me.materials.append(conc)
        me.materials.append(net)
        from weather import slope as texture_bank
        cover=mat('岸坡 · 草皮与露土 '+str(s),'605e30',.94)
        texture_bank(cover,['785732','585425','3d461c','30361b','5b602b'],.135,.31)
        me.materials.append(cover)
        lawn=mat('观景坡 · 低矮草坪 '+str(s),'647a31',.93)
        texture_bank(lawn,['8c6937','767537','5f712c','576c2a','768544'],.32,.083)
        me.materials.append(lawn)
        me.polygons.foreach_set('material_index',ids)
        me.polygons.foreach_set('use_smooth',[q in (2,8) for q in ids]);me.update()
        obj=bpy.data.objects.new('左岸 · 库区及丘陵' if s>0 else '右岸 · 分水岭切坡',me);coll(P).objects.link(obj)
        obj['reference']='GLO-30, resampled, terrain adjusted near cuts. See references/local.json.'
        from mathutils.bvhtree import BVHTree
        _bvh[s]=BVHTree.FromPolygons(vv,ff)
        for i in range(len(rows)-1):
            a,c=rows[i][0],rows[i+1][0]
            b.add(rock,[a,c,(c[0],c[1],19),(a[0],a[1],19)],[(0,1,2,3) if s==1 else (3,2,1,0)])
        def p(x,v,off=.12):
            y=axis(x)+s*(cut(x,s)[0]+v)
            return (x,y,surface_z(x,y)+off)
        t=batch(P,'检修便道与边坡截水沟')
        dr=batch(P,'跌水沟、槽壁与汇水井')
        def keep(x,v):
            px,py,height=p(x,v,0)
            return clear_route(px,py,s,1.5)
        # Service lane and edge marking share vertices. Take it past the bend
        # to avoid an abrupt end where the forest begins.
        last=None
        for x in range(-2012,1841,4):
            # Outboard descents are the road here, not a parallel carriageway
            # at the edge of the cut. From downstream this is a grass bench.
            if 192<=x<(712 if s==1 else 474):
                last=None
                continue
            y,zh=cut(x,s)
            if not keep(x,4.8):
                if s<0 and 191<x<227: last=None;continue
                if s>0 and abs(x-209)<17:last=None;continue
            # Taper the visible paving into the hardstanding. Keep the
            # service track lighter than the village through-road.
            apron=smooth((x-474)/58) if x>=474 else smooth((190-x)/38)
            rw=.26+.74*apron
            row=[p(x,4.8+(k-4.8)*rw,min(h,h*apron-.022*(1-apron))) for k,h in
                 ((1.19,-.33),(1.64,.14),(1.87,.151),(2.02,.151),(4.8,.19),
                  (7.58,.151),(7.73,.151),(7.96,.14),(8.56,-.26))]
            if last:
                for j in range(8):
                    m=deep if j in (0,7) else (pavement if j in (2,5) else tarmac)
                    if x<-196:
                        # Trial navigation view: pale, unmarked outer track on
                        # the steeper bank, darker spillway-side service lane.
                        m=earth if j in (0,7) else (pavement if s<0 else tarmac)
                    elif x>474:m=earth if j in (0,7) else pavement
                    verts4=[last[j],row[j],row[j+1],last[j+1]]
                    t.add(m,verts4 if s>0 else verts4[::-1],[(0,1,2),(0,2,3)])
            if -1792<=x<-1220 and s<0:
                # Continuous blue steel crash barrier on the pale service road.
                k=p(x,1.34,.449)
                t.box(zinc,k,(.154,.123,1.093))
                t.box(conc,p(x,1.34,.076),(.36,.32,.29))
                for h in (.558,.826):
                    t.beam(rail_blue,p(x,1.34,h),p(x+4,1.34,h),.152,.264)
                    t.beam(steel,p(x,1.34,h-.122),p(x+4,1.34,h-.122),.15,.033)
                if x%12==0:t.box(ivory,p(x,1.34,.968),(.129,.074,.104))
            last=row
        if s>0:
            # Light revetment at the lower discharge outlet. Keep the
            # joints below the secondary grassy berm, off the public road.
            for x in range(224,268,8):
                high=min(17.,(_grade(x,s)-39.5)*.67)
                if high<2.:continue
                marks=[1.4]+[v for v in (3,6,9,11,15) if v<high-.03]+[high]
                for u,v in zip(marks,marks[1:]):
                    dr.beam(deep,p(x,u,.054),p(x,v,.054),.086,.088)
        if s>0:
            # The edges of a square beam used to clear the embankment on the
            # downhill side. Use a continuous, recessed channel with returns into
            # the actual triangle surface. Order each section across the run.
            def runoff(centres,across,width,rise):
                dx,dy=across
                last=None
                for px,py,pz in centres:
                    def h(u):
                        xx,yy=px+u*dx,py+u*dy
                        return xx,yy,surface_z(xx,yy)
                    a,b0=h(-width/2),h(width/2)
                    # Bed follows the grade. Limit crossfall to avoid a
                    # visibly twisted channel on steep changes of slope.
                    edge=max(-.12,min(.12,(b0[2]-a[2])*.5))
                    def node(u,dz):
                        xx,yy,zz=h(u*width*.5)
                        return xx,yy,zz-.64 if dz is None else pz+rise+u*edge+dz
                    row=[node(u,dz) for u,dz in [(-1,None),(-1,.055),(-.60,.055),
                            (-.55,-.018),(0,-.018),(.55,-.018),(.60,.055),(1,.055),(1,None)]]
                    if last:
                        for i in range(8):
                            dr.add(deep if i in (3,4) else pavement,[last[i],row[i],row[i+1],last[i+1]],
                                   [(0,1,2),(0,2,3)])
                    else:dr.add(conc,row,[tuple(range(9))])
                    last=row
                dr.add(conc,last,[tuple(reversed(range(9)))])
            for v in (11,24,33):
                start,end=(264,454) if v!=33 else (277,443)
                runoff((p(xx*.5,v,0) for xx in range(2*start,2*end+1)),(0,1),.99,.114)
            for x in [264,294,362,432,454]:
                end=24 if x in (264,454) else 33
                runoff((p(x,u*.5,0) for u in range(2*end+1)),(-1,0),1.14,.139)
        # Grade each gutter on the actual flat bench. Do not draw it across
        # shallow lowlands, house lots, access ramps or the concrete outlet.
        spans=drain_stations(s)
        tiers=[11]+[30+21*i for i in range(7)]
        def allowed(x,v):
            if abs(x-ex)<188 or (s>0 and 196<x<740 and v<45):return False
            if s>0 and -55<x<453 and v>17 and v+cut(x,s)[0]>239:return False
            return keep(x,v) and v<=limit_cut(x,s)+4.
        for v in tiers:
            for x in range(spans[0],spans[-1],4):
                if not allowed(x+2,v):continue
                a,c=p(x,v,.092),p(x+4,v,.092)
                if abs(c[2]-a[2])>1.58:continue
                t.beam(pavement,a,c,.88,.204)
                t.beam(deep,p(x,v,.205),p(x+4,v,.205),.34,.038)
                for dv in (-.346,.346):
                    t.beam(conc,p(x,v+dv,.206),p(x+4,v+dv,.206),.202,.16)
        for station in spans:
            def sp(v,z):return p(drain_x(station,s,v),v,z)
            for i,v in enumerate(tiers):
                x=drain_x(station,s,v)
                if not allowed(x,v):continue
                a=p(x,v,.18)
                dr.box(conc,a,(1.36,1.25,.38))
                dr.box(deep,p(x,v,.376),(.96,.82,.037))
                for k in range(-3,4):dr.box(grille,(a[0]+.125*k,a[1],a[2]+.252),(.053,.82,.054))
                if i==0:continue
                prev=tiers[i-1]
                if not allowed(drain_x(station,s,prev),prev):continue
                route=[prev,prev+2] if i==1 else [prev,prev+2,prev+5]
                route.extend([v-11,v-6,v-2,v])
                for u,w in zip(route,route[1:]):
                    mid=(u+w)/2
                    if not keep(drain_x(station,s,mid),mid):continue
                    dr.beam(pavement,sp(u,.083),sp(w,.083),.79,.24)
                    dr.beam(deep,sp(u,.217),sp(w,.217),.398,.044)
                    for dx in (-.32,.32):
                        a,c=sp(u,.26),sp(w,.26)
                        dr.beam(pavement,(a[0]+dx,*a[1:]),(c[0]+dx,*c[1:]),.148,.17)
        for x in range(-230,241,28):
            if s>0 and -217<x<194:continue
            if x<190 and keep(x,8):
                xx,yy,zz=p(x,8);lamp(t,xx,yy,zz,-s,6.4)
    for side in [-1,1]:
        h=62.1 if side<0 else 35
        w=batch('08 各分区水面','枢纽外延 · 上游弯道' if side<0 else '枢纽外延 · 下游河道')
        bank=batch(P,'外延航道 · 临水护脚与斜坡分缝')
        for a,c in zip(verts,verts[1:]):
            if abs(a)<740 or abs(c)<740 or a*side<=0:continue
            for k in (-1,1):
                def row(x):
                    edge=axis(x)+k*half(x)
                    if x==740 and k==1:
                        return [(x,edge-k*u,h+dz) for u,dz in ((9.9,-3.3),(6.1,-.28),(5,.55),(.5,4.13),(0,4.5))]
                    return [(x,edge-k*u,h+dz) for u,dz in ((9.9,-3.4),(6.12,-.29),(5.26,.41),(.55,4.14),(0,4.5 if side>0 else 4.7))]
                p,q=row(a),row(c)
                for j,m in enumerate((deep,wet,conc if side>0 else pavement,light)):
                    pts=[p[j],q[j],q[j+1],p[j+1]]
                    bank.add(m,pts if k>0 else pts[::-1],[(0,1,2),(0,2,3)])
                if a%20==0:bank.beam(joint,p[1],p[3],.072,.084)
            w.xy(aqua,[(a,axis(a)-half(a)),(c,axis(c)-half(c)),(c,axis(c)+half(c)),(a,axis(a)+half(a))],h-.31,h)
    # The OSM line leaves the corridor here. Use the DSM alone on the
    # remaining 2 km, without extrapolating the navigable channel.
    for x0,x1 in [(6190,6210)]+[(x,x+40) for x in range(6210,8391,40)]:
        strip=[(x,y,base_z(x,y)-max(0.,1.-(x-6190.)/38.)*23)
               for x in (x0,x1) for y in range(-3520,3521,40)]
        n=len(strip)//2
        b.add(land,strip,[(i,i+n,i+n+1,i+1) for i in range(n-1)])
    # Bridge access and short intersection on the left bank.
    for i in range(251,324,2):
        h=69+(i-251)*.0205
        # Solid sloping base and gravel shoulders. Avoid showing daylight
        # below the final metres where the asphalt leaves the bridge.
        for d in (-1,1):
            def lip(v,f):
                return [(209+d*4.69,v,f-.016),(209+d*4.98,v,f-.032),
                        (209+d*5.77,v,f-.47),(209+d*6.4,v,f-1.32)]
            row=lip(i,h);row2=lip(i+2,h+.041)
            for k,m in enumerate((pavement,earth,earth)):
                verts=[row[k],row[k+1],row2[k+1],row2[k]]
                b.add(m,verts if d>0 else verts[::-1],[(0,1,2),(0,2,3)])
        b.beam(deep,(209,i,h-.694),(209,i+2,h-.653),9.42,1.17)
        b.beam(tarmac,(209,i,h-.08),(209,i+2,h-.039),9.5,.16)
        for x in [204.7,213.3]:
            b.beam(ivory,(x,i,h+.022),(x,i+2,h+.063),.112,.028)
        if i%6==5:
            for x in (208.85,209.15):b.beam(gold,(x,i,h+.022),(x,i+2,h+.063),.124,.028)
        if i%22==1:lamp(b,203.74,i,h,1,7)
    for j in (-1,1):stripe(b,(209+j*.15,-206),(209+j*.15,-181.03),69.024,.119,2.45,3.95,gold)
    _land_routes(b)
    from levee import rim
    rim(_grade,surface_z)
    from tailwater import riverside_road
    riverside_road(surface_z)
    from lookout import build_steps
    build_steps(surface_z)
    from tailwater import verge
    verge(surface_z,_grade)
    # An observation hardstanding near the mapped viewing platform; no claim of as-built survey.
    b.block(pavement,-485,-359,315,351,88,93.69)
    # Uncovered viewing bay with dark posts, timber rails and individual
    # paving bands. October holiday view in Guangxi Daily, 2026-10-12.
    wood=mat('观测台 · 深棕栏杆','663F32',.63,0,.93,.012,'47291D')
    slab=mat('观测台 · 砖红色铺装','A96149',.78,0,1.3,.025,'7A4738')
    b.block(slab,-444,-406,315,331,93.69,93.78)
    for u in range(-443,-406):
        b.box(joint,(u,323,93.784),(.024,15.88,.011))
    for u in range(-444,-405,2):
        b.box(wood,(u,315.46,94.43),(.24,.24,1.35))
        b.box(wood,(u,315.46,95.14),(.31,.31,.119))
    for z in (93.99,94.91):
        b.box(wood,(-425,315.46,z),(38,.172,.154))
    for j in range(211):
        b.box(wood,(-443.9+j*.18,315.46,94.44),(.063,.087,.92))
    for u in range(-478,-367,9):
        if -448<u<-401:continue
        b.box(strut,(u,320.2,95.45),(.20,.20,3.6))
        b.box(strut,(u,325.8,95.45),(.20,.20,3.6))
        b.box(roof,(u,323.,97.32),(8.97,6.66,.24))
        b.box(steel,(u,323.,97.1),(.15,6.65,.34))
    for u in [-467,-421,-383]:
        b.box(ivory,(u,339,94.5),(9.6,2.69,1.65))
        b.box(glass,(u,339,95.33),(9.38,2.61,1.16))
        b.box(light,(u,339,96.04),(9.64,2.7,.31))
        for k in range(-4,5):b.box(steel,(u+k,339,95.32),(.112,2.68,1.14))
        for x in (-3.4,3.4):
            b.tube(black,(u+x,337.57,94.24),(u+x,340.43,94.24),.56,12)
    for x in [-475,-448,-421,-394,-367]:
        lamp(b,x,350.,93.7,-1,8)
    b.block(tarmac,-480,-366,332,346,93.69,93.78)
    for x0,x1 in ((-484,-444),(-406,-360)):rails(b,(x0,315.46),(x1,315.46),93.71,paint=wood)
    for x in range(-480,-371,4):
        stripe(b,(x,332),(x+1,337),93.81,.12,7,1)



