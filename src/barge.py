"""Moored, fabric-covered bulk carrier. Generic scale reference, in metres."""
from palette import *

_canvas = mat('驳船 | 油布绿', '306157', .87, 0, .74, .015, '214B43')
_seam = mat('驳船 | 防水包边', '42796C', .77)
_deck = mat('驳船 | 舷板', '176B58', .59, .16)
_bottom = mat('驳船 | 船底红', '984331', .71)
_hull = mat('驳船 | 船体漆', '233846', .43, .22)


_hemp = mat('系缆 | 麻褐编缆', 'BFA373', .84)
_rubber = mat('系缆 | 旧胎花纹', '293033', .9)
def _mooring_geometry(x,y,sgn):
    """Local station plan matching waterworks._berth; no extra ship translation."""
    bank=(1 if y>0 else -1)*sgn
    d=-1 if x<0 else 1
    bollards=[((d*((383 if d<0 else 375)+25*i)-x)*sgn,i) for i in range(13)]
    # Align the hanging tyres to the grille on the inner finger of each
    # actual berth. Keep extra tyres between contacts on the water side.
    touches=[u+(1 if u<0 else -1)*1.005 for u,i in bollards if -31.5<u<26.]
    return bank,bollards,touches

def _line(b,m,pts,r=.048):
    for a,c in zip(pts,pts[1:]):b.tube(m,a,c,r,8)

def _fasten(make,x,y,z,sgn,bank,bollards):
    """Two indicative breast/spring lines per vessel, tied to existing posts.

    These are scale details, not a certified rigging plan. The low sag over
    the water terminates on a protected lip before wrapping the bollard.
    """
    b=make('靠泊 · 导缆滚轮与系缆绳')
    height=(66.8 if x<0 else 39.5)-z
    edge=83.43-abs(y)
    target=84.28-abs(y)
    def pt(u,v,h):return (u,bank*v,h)
    for a in (-29.48,24.89):
        dest,idx=min(bollards,key=lambda item:abs(item[0]-a))
        back=1 if a>dest else -1
        # Pedestal and roller at the rail. Incoming line stays outboard
        # of the hatch and clear of the lifelines, top z=2.34 local.
        b.box(_hull,pt(a,5.28,1.491),(1.36,.91,.142))
        for k in (-1,1):
            b.tube(steel,pt(a+k*.40,5.12,1.52),pt(a+k*.40,5.12,2.00),.137,12)
            b.tube(gold,pt(a+k*.40,5.12,1.96),pt(a+k*.40,5.12,2.04),.18,12)
            b.box(_deck,pt(a+k*.242,5.56,1.99),(.103,.34,1.10))
        b.tube(steel,pt(a-.39,5.56,2.465),pt(a+.39,5.56,2.465),.15,14)
        b.tube(gold,pt(a-.18,5.56,2.465),pt(a+.18,5.56,2.465),.159,14)
        for turn in (0,1):
            for j in range(0,24,12):
                k=1 if j==0 else -1
                _line(b,_hemp,[pt(a+.4*k+.193*cos((i+j)*pi/12),5.12+.193*sin((i+j)*pi/12),1.670+.107*turn) for i in range(-6,7)])
            for k in (-1,1):
                _line(b,_hemp,[pt(a-.4,5.12+.193*k,1.67+.107*turn),pt(a+.4,5.12+.193*k,1.67+.107*turn)])
        _line(b,_hemp,[pt(a-.4,5.313,1.777),pt(a,5.42,2.55),pt(a,5.56,2.664)])
        # The final metre of the line passes over the pier edge. Keep the
        # lead clear of its central ladder and the rubber face below it.
        fair=dest+back*.678
        b.box(steel,pt(fair,edge+.13,height+.074),(.56,.39,.145))
        b.tube(_rubber,pt(fair-.27,edge+.03,height+.157),pt(fair+.27,edge+.03,height+.157),.104,10)
        rope=[]
        for j in range(19):
            f=j/18
            zz=2.664+(height+.31-2.664)*f-.40*f*(1-f)
            rope.append(pt(a+(fair-a)*f,5.56+(edge+.03-5.56)*f,zz))
        _line(b,_hemp,rope,.054)
        loop=[pt(dest+back*.289*cos(j*pi/14),target+.289*sin(j*pi/14),height+.374+.078*j/28) for j in range(29)]
        _line(b,_hemp,[rope[-1],*loop],.054)
        _line(b,_hemp,[loop[-1],pt(fair+.13*back,edge+.08,height+.36)],.048)

def mooring(x,y,z,sgn=1):
    """Place centre of waterline at (x,y,z). Bow points downstream for sgn=1."""
    if sgn not in (-1, 1):
        raise ValueError("sgn must be 1 or -1")
    group = '09 内河集装箱船 · 比例参照'
    prefix = '篷布散货驳船 [%g, %g] · ' % (x, y)
    parts = []
    bank,bollards,touches=_mooring_geometry(x,y,sgn)

    def make(label):
        b = batch(group,prefix+label)
        parts.append((b,len(b.v)))
        return b

    # Shallow chines, tapered stern quarters and a flared bow. Superstructure
    # and deck gear below use the same local waterline, irrespective of heading.
    b = make('舷侧与甲板')
    stations = [(-37.,3.66),(-36.56,4.73),(-35.4,5.52),(-33.4,5.85),(-28.,5.85),
                (26.5,5.85),(28.9,5.7),(31.3,5.16),(33.54,4.13),(35.2,2.77),
                (36.46,1.14),(37.,.14)]
    sides = [(u,v*s) for s in (-1,1)
             for u,v in (stations if s==-1 else reversed(stations))]
    n = len(sides)
    prev = None
    for level, flare, shrink, material in [
            (-2.55,.78,1.,_bottom),(-2.17,.96,.85,_bottom),
            (-.32,.985,.44,_bottom),(.21,.997,.31,_bottom),
            (1.10,1.,.02,_hull),(1.18,1.,.01,ivory),(1.42,1.,0.,_deck)]:
        ring = []
        for u, v in sides:
            f = max(0.,(abs(u)-26.)/11.)**2
            bend = -2.35 if u>0 else 3.0
            ring.append((u+bend*f*shrink,v*flare*(1.-.32*f*shrink),level))
        if prev is not None:
            b.add(material,prev+ring,[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)])
        else:
            b.add(material,ring,[tuple(reversed(range(n)))])
        prev = ring
    b.add(_deck,prev,[tuple(range(n))])
    for s in (-1,1):
        b.box(dark,(-3.45,s*5.89,1.02),(59.8,.13,.12))
        rails(b,(-33.3,s*5.62),(26.7,s*5.62),1.42,.92,_seam,2.52,.032)
        b.box(gold,(.4,s*5.09,1.43),(53.,.057,.019))
        for (u0,v0),(u1,v1) in zip(stations,stations[1:]):
            if u0>=26.5 or u1<=-33.4:
                a,c=(u0,s*(v0-.14)),(u1,s*(v1-.14))
                b.beam(_deck,(*a,1.67),(*c,1.67),.156,.53)
                b.beam(ivory,(*a,1.96),(*c,1.96),.18,.068)
        tyres=touches.copy() if s==bank else []
        for u in (-32.4,-25.,-14.,-3.,8.,19.,26.35):
            if all(abs(up-u)>1.58 for up in tyres):tyres.append(u)
        for u in sorted(tyres):
            # Hanging tyre fenders, with open centres.
            pts,fs=[],[]
            for i in range(12):
                for j in range(5):
                    t,a=i*pi/6,j*2*pi/5
                    q=.337+.084*cos(a)
                    pts.append((u+q*cos(t),s*5.913+.084*sin(a),.77+q*sin(t)))
                    k=5*i+j
                    fs.append((k,5*i+(j+1)%5,5*((i+1)%12)+(j+1)%5,(k+5)%60))
            b.add(dark,pts,fs)
            for j in (-1,1):
                b.beam(zinc,(u+j*.17,s*5.92,1.055),(u+j*.31,s*5.57,1.52),.033)
    b.box(_deck,(-36.88,0,1.69),(.22,7.17,.54))

    # Slight longitudinal droop between transverse bows and an overlapping
    # reinforced hem. The arch narrows at both ends of the hold.
    b = make('散货舱 · 绿色软篷')
    b.box(_hull,(.5,0,1.92),(52.9,9.51,1.0))
    b.box(_deck,(.5,0,2.40),(53.,9.69,.19))
    for s in (-1,1):
        for j in range(24):
            b.box(_deck,(-25.47+j*2.253,s*4.79,1.90),(.112,.13,.97))
    pts, fs = [], []
    count, across = 23,12
    for i in range(4*count+1):
        u=-25.87+52.74*i/(count*4)
        shrink=max(0.,1.-min(i,4*count-i)/2.5)
        for j in range(across+1):
            v=2*j/across-1
            arch=(1-v*v)**.72
            bow=1.05-.43*shrink-.136*sin(pi*(i%4)/4)**2
            pts.append((u,4.79*v,2.48+arch*bow))
            if i and j:
                k=len(pts)-1
                fs.append((k-across-2,k-1,k,k-across-1))
        if not i%4:
            for a,c in zip(pts[-across-1:-1],pts[-across:]):
                b.beam(_seam,a,c,.067,.038)
            for s in (-1,1):
                b.beam(_seam,(u,s*4.79,2.47),(u-.12,s*4.83,1.75),.04)
    fs.extend([tuple(range(across+1)),tuple(reversed(range(len(pts)-across-1,len(pts))))])
    b.add(_canvas,pts,fs)
    for i in (2,10):
        for row in range(4*count):
            k=row*(across+1)+i
            a,c=pts[k],pts[k+across+1]
            b.beam(_seam,a,c,.063,.038)

    b=make('尾楼 · 驾驶室与小吊臂')
    b.box(steel,(-31.16,0,1.68),(8.23,8.67,.52))
    b.box(ivory,(-31.24,0,3.01),(7.62,8.14,2.14))
    b.box(_deck,(-31.17,0,4.18),(8.33,9.62,.20))
    for s in (-1,1):
        for u in (-33.96,-32.37,-30.78,-29.19):
            b.box(glass,(u,s*4.085,3.21),(.92,.054,.71))
        rails(b,(-35.22,s*4.72),(-27.13,s*4.72),4.28,.99,ivory,2.03,.038)
        for j in (-2,-1,0,1,2):
            b.box(glass,(-31.24+s*3.83,j*1.51,3.21),(.061,.91,.71))
        b.box(strut,(-34.69,s*2.92,4.93),(.88,.85,1.38))
        b.tube(dark,(-34.69,s*2.92,5.61),(-34.69,s*2.92,6.28),.22,8)
        b.box(ruby,(-34.69,s*2.92,5.46),(.9,.87,.28))
        b.tube(red,(-33.43,s*4.26,4.70),(-31.66,s*4.26,4.70),.35,10)
    b.box(ivory,(-29.65,0,4.81),(4.02,7.70,1.06))
    b.box(glass,(-29.65,0,5.88),(4.05,7.72,1.12))
    for s in (-1,1):
        for i in range(-3,4):
            b.box(ivory,(-29.65+s*2.04,1.21*i,5.88),(.088,.08,1.13))
        for i in (-1,0,1):
            b.box(ivory,(-29.65+1.27*i,s*3.88,5.88),(.076,.086,1.15))
    b.box(ivory,(-29.65,0,6.51),(4.81,8.42,.19))
    b.box(_deck,(-29.65,0,6.63),(4.58,8.19,.056))
    b.tube(ivory,(-30.07,0,6.64),(-30.07,0,9.46),.084,8)
    b.box(ivory,(-30.07,0,8.37),(.16,3.12,.112))
    b.box(ivory,(-30.07,0,9.52),(.33,2.26,.18))
    # A small stowed stores derrick on the aft deck.
    b.tube(gold,(-36.,-1.36,1.42),(-36.,-1.36,3.76),.21,10)
    b.beam(gold,(-36.,-1.36,3.75),(-36.,2.93,4.64),.235,.28)
    b.beam(steel,(-36.,-1.36,2.48),(-36.,1.04,4.14),.14)
    b.beam(dark,(-36.,2.86,4.62),(-36.,2.86,3.18),.044)
    b.box(gold,(-36.,2.86,3.18),(.25,.28,.40))
    for s in (-1,1):
        b.tube(steel,(29.21,s*2.38-.92,2.05),(29.21,s*2.38+.92,2.05),.46,10)
        for q in (-.86,.86):
            b.tube(gold,(29.21,s*2.38+q-.068,2.05),(29.21,s*2.38+q+.068,2.05),.62,10)
        b.beam(dark,(29.21,s*2.38,2.42),(32.64,s*2.38,1.49),.13)
        for u in (30.95,32.17):
            b.tube(steel,(u,s*4.,1.42),(u,s*4.,1.93),.18,8)
            b.tube(gold,(u,s*4.,1.93),(u,s*4.,2.01),.235,8)
    b.box(_hull,(31.44,0,1.65),(2.53,1.98,.46))
    b.box(_deck,(31.44,0,1.91),(2.66,2.09,.102))
    b.tube(ivory,(34.48,0,1.42),(34.48,0,5.16),.088,8)
    b.box(ivory,(34.48,0,4.45),(.13,2.12,.131))

    _fasten(make,x,y,z,sgn,bank,bollards)

    # Rotate both horizontal axes together to preserve the winding of all faces.
    for part, offset in parts:
        part.v[offset:] = [(x+sgn*u,y+sgn*v,z+h) for u,v,h in part.v[offset:]]

